"""
Script CLI pour analyser une image dermatologique
Usage: python analyze_image.py <path_to_image>
"""

import sys
import cv2
import numpy as np
from pathlib import Path
import argparse

# Ajouter le répertoire parent au path
sys.path.append(str(Path(__file__).parent))

from src.preprocessing import ImagePreprocessor, resize_image
from src.morphology import MorphologicalOperations
from src.segmentation import LesionSegmentation
from src.feature_extraction import FeatureExtractor
from utils.image_utils import bgr_to_rgb, create_overlay


def analyze_lesion(image_path, output_dir=None, save_results=True):
    """
    Analyse complète d'une lésion cutanée
    
    Args:
        image_path: Chemin vers l'image
        output_dir: Dossier de sortie pour les résultats
        save_results: Sauvegarder les résultats
        
    Returns:
        Dictionnaire avec tous les résultats
    """
    print("=" * 70)
    print("🔬 ANALYSE DE LÉSION CUTANÉE")
    print("=" * 70)
    
    # Vérifier que le fichier existe
    if not Path(image_path).exists():
        print(f"❌ Erreur: Le fichier {image_path} n'existe pas")
        return None
    
    # Charger l'image
    print(f"\n📂 Chargement de l'image: {image_path}")
    image = cv2.imread(str(image_path))
    
    if image is None:
        print("❌ Erreur: Impossible de charger l'image")
        return None
    
    print(f"✅ Image chargée: {image.shape[1]}x{image.shape[0]} pixels")
    
    # Redimensionner si nécessaire
    image = resize_image(image, max_size=800)
    
    # Créer le dossier de sortie
    if output_dir is None:
        output_dir = Path(image_path).parent / "results"
    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True)
    
    results = {'original_path': str(image_path)}
    
    # 1. Prétraitement
    print("\n" + "─" * 70)
    print("1️⃣ PRÉTRAITEMENT")
    print("─" * 70)
    
    preprocessor = ImagePreprocessor()
    preprocess_results = preprocessor.preprocess_pipeline(
        image,
        remove_hair=True,
        enhance_contrast=True,
        reduce_noise=True,
        normalize=True
    )
    
    processed_image = preprocess_results['final']
    results['preprocessed'] = processed_image
    
    print("✅ Suppression des poils")
    print("✅ Réduction du bruit")
    print("✅ Amélioration du contraste")
    print("✅ Normalisation des couleurs")
    
    if save_results:
        cv2.imwrite(str(output_dir / "1_preprocessed.jpg"), processed_image)
    
    # 2. Opérations morphologiques
    print("\n" + "─" * 70)
    print("2️⃣ OPÉRATIONS MORPHOLOGIQUES")
    print("─" * 70)
    
    morph = MorphologicalOperations()
    
    gradient = morph.gradient(processed_image, kernel_size=5)
    print("✅ Gradient morphologique calculé")
    
    if save_results:
        cv2.imwrite(str(output_dir / "2_gradient.jpg"), gradient)
    
    results['gradient'] = gradient
    
    # 3. Segmentation
    print("\n" + "─" * 70)
    print("3️⃣ SEGMENTATION")
    print("─" * 70)
    
    segmenter = LesionSegmentation()
    
    # Tester plusieurs méthodes
    print("🔍 Test de différentes méthodes de segmentation...")
    
    methods = {
        'Otsu': segmenter.otsu_segmentation,
        'Hybride': segmenter.hybrid_segmentation,
        'Couleur': segmenter.color_based_segmentation
    }
    
    best_mask = None
    best_method = None
    max_area = 0
    
    for name, method in methods.items():
        try:
            mask, _ = method(processed_image)
            area = np.sum(mask > 0)
            print(f"  • {name}: {area} pixels")
            
            if area > max_area and area < image.shape[0] * image.shape[1] * 0.8:
                max_area = area
                best_mask = mask
                best_method = name
        except Exception as e:
            print(f"  ⚠️ {name}: Erreur - {str(e)[:50]}")
    
    if best_mask is None:
        print("❌ Échec de la segmentation")
        return None
    
    print(f"\n✅ Meilleure méthode: {best_method} ({max_area} pixels)")
    
    # Affiner la segmentation
    best_mask = segmenter.refine_segmentation(best_mask, min_area=100)
    best_mask = segmenter.get_largest_lesion(best_mask)
    
    # Trouver les contours
    contours = segmenter.find_contours(best_mask)
    
    if not contours:
        print("❌ Aucun contour trouvé")
        return None
    
    print(f"✅ {len(contours)} lésion(s) détectée(s)")
    
    # Créer les visualisations
    contoured_image = segmenter.draw_contours(
        processed_image, contours, color=(0, 255, 0), thickness=2
    )
    overlay = create_overlay(processed_image, best_mask, color=(0, 255, 0), alpha=0.3)
    
    results['mask'] = best_mask
    results['contoured'] = contoured_image
    results['overlay'] = overlay
    
    if save_results:
        cv2.imwrite(str(output_dir / "3_mask.jpg"), best_mask)
        cv2.imwrite(str(output_dir / "3_contoured.jpg"), contoured_image)
        cv2.imwrite(str(output_dir / "3_overlay.jpg"), overlay)
    
    # 4. Extraction de caractéristiques
    print("\n" + "─" * 70)
    print("4️⃣ EXTRACTION DE CARACTÉRISTIQUES")
    print("─" * 70)
    
    extractor = FeatureExtractor()
    features = extractor.extract_all_features(image, best_mask)
    
    # Afficher les principales caractéristiques
    print("\n📊 Caractéristiques Géométriques:")
    geo_keys = ['geo_area', 'geo_perimeter', 'geo_circularity', 
                'geo_solidity', 'geo_aspect_ratio']
    for key in geo_keys:
        if key in features and isinstance(features[key], (int, float, np.number)):
            print(f"  • {key.replace('geo_', '').replace('_', ' ').title()}: {features[key]:.2f}")
    
    print("\n🎨 Caractéristiques de Couleur:")
    color_keys = ['color_R_mean', 'color_G_mean', 'color_B_mean',
                  'color_H_mean', 'color_S_mean', 'color_V_mean']
    for key in color_keys:
        if key in features and isinstance(features[key], (int, float, np.number)):
            print(f"  • {key.replace('color_', '').replace('_', ' ')}: {features[key]:.1f}")
    
    results['features'] = features
    
    # 5. Score ABCD
    print("\n" + "─" * 70)
    print("5️⃣ SCORE ABCD (Évaluation Mélanome)")
    print("─" * 70)
    
    abcd = extractor.get_abcd_score(features)
    
    print(f"\n  🔸 Asymétrie (A):  {abcd.get('A', 'N/A')} / 2")
    print(f"  🔸 Bord (B):       {abcd.get('B', 'N/A')} / 2")
    print(f"  🔸 Couleur (C):    {abcd.get('C', 'N/A')} / 2")
    print(f"  🔸 Diamètre (D):   {abcd.get('D', 'N/A')} / 2")
    print(f"\n  🏆 Score Total:    {abcd.get('total_score', 'N/A')} / 8")
    
    interpretation = abcd.get('interpretation', '')
    
    if 'bénigne' in interpretation.lower():
        icon = "✅"
    elif 'hautement' in interpretation.lower():
        icon = "🚨"
    else:
        icon = "⚠️"
    
    print(f"\n  {icon} Interprétation: {interpretation}")
    
    results['abcd'] = abcd
    
    # Sauvegarder les résultats dans un fichier texte
    if save_results:
        report_path = output_dir / "report.txt"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write("RAPPORT D'ANALYSE DE LÉSION CUTANÉE\n")
            f.write("=" * 70 + "\n\n")
            f.write(f"Image: {image_path}\n")
            f.write(f"Date: {Path(__file__).stat().st_mtime}\n\n")
            
            f.write("SCORE ABCD:\n")
            f.write(f"  - Asymétrie (A): {abcd.get('A', 'N/A')}\n")
            f.write(f"  - Bord (B): {abcd.get('B', 'N/A')}\n")
            f.write(f"  - Couleur (C): {abcd.get('C', 'N/A')}\n")
            f.write(f"  - Diamètre (D): {abcd.get('D', 'N/A')}\n")
            f.write(f"  - Total: {abcd.get('total_score', 'N/A')}\n\n")
            f.write(f"INTERPRÉTATION: {interpretation}\n\n")
            
            f.write("CARACTÉRISTIQUES PRINCIPALES:\n")
            for key in geo_keys + color_keys:
                if key in features and isinstance(features[key], (int, float, np.number)):
                    f.write(f"  - {key}: {features[key]:.2f}\n")
        
        print(f"\n💾 Rapport sauvegardé: {report_path}")
    
    # Résumé final
    print("\n" + "=" * 70)
    print("✅ ANALYSE TERMINÉE AVEC SUCCÈS")
    print("=" * 70)
    
    if save_results:
        print(f"\n📁 Résultats sauvegardés dans: {output_dir}")
        print("\nFichiers générés:")
        print("  • 1_preprocessed.jpg - Image prétraitée")
        print("  • 2_gradient.jpg - Gradient morphologique")
        print("  • 3_mask.jpg - Masque de segmentation")
        print("  • 3_contoured.jpg - Contours de la lésion")
        print("  • 3_overlay.jpg - Superposition")
        print("  • report.txt - Rapport d'analyse")
    
    return results


def main():
    """Fonction principale CLI"""
    parser = argparse.ArgumentParser(
        description='Analyse automatique de lésions cutanées',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples:
  python analyze_image.py image.jpg
  python analyze_image.py image.jpg --output ./results
  python analyze_image.py image.jpg --no-save
        """
    )
    
    parser.add_argument('image', type=str, help='Chemin vers l\'image à analyser')
    parser.add_argument('--output', '-o', type=str, default=None,
                       help='Dossier de sortie pour les résultats')
    parser.add_argument('--no-save', action='store_true',
                       help='Ne pas sauvegarder les résultats')
    
    args = parser.parse_args()
    
    # Analyser l'image
    results = analyze_lesion(
        args.image,
        output_dir=args.output,
        save_results=not args.no_save
    )
    
    if results is None:
        sys.exit(1)
    
    sys.exit(0)


if __name__ == "__main__":
    main()
