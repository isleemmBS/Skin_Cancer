"""
Système de Détection et Segmentation de Lésions Cutanées
Application Streamlit Interactive
"""

import streamlit as st
import cv2
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import sys
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.append(str(Path(__file__).parent))

from src.preprocessing import ImagePreprocessor, resize_image
from src.morphology import MorphologicalOperations
from src.segmentation import LesionSegmentation
from src.feature_extraction import FeatureExtractor
from utils.image_utils import (
    load_image_from_upload, bgr_to_rgb, create_overlay,
    add_text_to_image, ensure_color, normalize_for_display
)


# Configuration de la page
st.set_page_config(
    page_title="Diagnostic CAO - Lésions Cutanées",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Styles CSS personnalisés
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #ff7f0e;
        margin-top: 1rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


def main():
    """Fonction principale de l'application"""
    
    # En-tête
    st.markdown('<h1 class="main-header">🔬 Système de Diagnostic CAO - Lésions Cutanées</h1>', 
                unsafe_allow_html=True)
    
    st.markdown("""
    <div class="warning-box">
        ⚠️ <b>Avertissement Médical</b> : Ce système est un outil d'assistance et ne remplace pas 
        l'expertise d'un dermatologue qualifié. Consultez toujours un professionnel de santé.
    </div>
    """, unsafe_allow_html=True)
    
    # Barre latérale pour les paramètres
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/microscope.png", width=80)
        st.title("⚙️ Paramètres")
        
        st.markdown("---")
        
        # Paramètres de prétraitement
        st.subheader("Prétraitement")
        remove_hair = st.checkbox("Suppression des poils", value=True)
        reduce_noise = st.checkbox("Réduction du bruit", value=True)
        enhance_contrast = st.checkbox("Amélioration du contraste", value=True)
        normalize_colors = st.checkbox("Normalisation des couleurs", value=True)
        
        st.markdown("---")
        
        # Paramètres morphologiques
        st.subheader("Morphologie Mathématique")
        morph_ops = st.multiselect(
            "Opérations à appliquer",
            ['gradient', 'opening', 'closing', 'tophat', 'blackhat', 'erosion', 'dilation'],
            default=['gradient', 'opening', 'closing']
        )
        
        kernel_size = st.slider("Taille du noyau", 3, 15, 5, step=2)
        kernel_shape = st.selectbox("Forme du noyau", ['ellipse', 'rect', 'cross', 'disk'])
        
        st.markdown("---")
        
        # Méthode de segmentation
        st.subheader("Segmentation")
        seg_method = st.selectbox(
            "Méthode de segmentation",
            ['Hybride', 'Otsu', 'Multi-Otsu', 'Watershed', 'GrabCut', 
             'Seuillage Adaptatif', 'Basée Couleur']
        )
        
        refine_seg = st.checkbox("Affiner la segmentation", value=True)
        min_area = st.slider("Aire minimale (pixels)", 50, 500, 100, step=50)
        
        st.markdown("---")
        
        # Extraction de caractéristiques
        st.subheader("Caractéristiques")
        show_features = st.checkbox("Extraire les caractéristiques", value=True)
        calculate_abcd = st.checkbox("Calculer le score ABCD", value=True)
    
    # Zone principale
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown('<h2 class="sub-header">📤 Upload d\'Image</h2>', unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader(
            "Choisissez une image dermatoscopique",
            type=['jpg', 'jpeg', 'png'],
            help="Formats supportés: JPG, JPEG, PNG"
        )
        
        if uploaded_file is not None:
            # Charger l'image
            image = load_image_from_upload(uploaded_file)
            
            if image is not None:
                # Redimensionner si trop grande
                image = resize_image(image, max_size=800)
                
                st.success("✅ Image chargée avec succès!")
                st.image(bgr_to_rgb(image), caption="Image Originale", use_container_width=True)
                
                # Informations sur l'image
                st.info(f"📐 Dimensions: {image.shape[1]} x {image.shape[0]} pixels")
    
    with col2:
        if uploaded_file is not None and image is not None:
            st.markdown('<h2 class="sub-header">🔍 Analyse et Résultats</h2>', 
                       unsafe_allow_html=True)
            
            # Créer des onglets pour les différentes étapes
            tabs = st.tabs([
                "Prétraitement", 
                "Morphologie", 
                "Segmentation", 
                "Caractéristiques"
            ])
            
            # Initialiser les processeurs
            preprocessor = ImagePreprocessor()
            morph_ops_processor = MorphologicalOperations()
            segmenter = LesionSegmentation()
            feature_extractor = FeatureExtractor()
            
            # TAB 1: Prétraitement
            with tabs[0]:
                st.subheader("Étapes de Prétraitement")
                
                with st.spinner("Prétraitement en cours..."):
                    preprocess_results = preprocessor.preprocess_pipeline(
                        image,
                        remove_hair=remove_hair,
                        enhance_contrast=enhance_contrast,
                        reduce_noise=reduce_noise,
                        normalize=normalize_colors
                    )
                
                # Afficher les résultats intermédiaires
                steps = []
                if remove_hair and 'hair_removed' in preprocess_results:
                    steps.append(('Suppression des poils', preprocess_results['hair_removed']))
                if reduce_noise and 'denoised' in preprocess_results:
                    steps.append(('Débruitage', preprocess_results['denoised']))
                if enhance_contrast and 'contrast_enhanced' in preprocess_results:
                    steps.append(('Amélioration du contraste', preprocess_results['contrast_enhanced']))
                if normalize_colors and 'normalized' in preprocess_results:
                    steps.append(('Normalisation', preprocess_results['normalized']))
                
                if steps:
                    cols = st.columns(min(len(steps), 2))
                    for idx, (title, img) in enumerate(steps):
                        with cols[idx % 2]:
                            st.image(bgr_to_rgb(img), caption=title, use_container_width=True)
                
                # Image finale du prétraitement
                processed_image = preprocess_results['final']
                st.success("✅ Prétraitement terminé")
            
            # TAB 2: Morphologie
            with tabs[1]:
                st.subheader("Opérations Morphologiques")
                
                if morph_ops:
                    with st.spinner("Application des opérations morphologiques..."):
                        morph_results = {}
                        
                        for op in morph_ops:
                            if op == 'gradient':
                                morph_results[op] = morph_ops_processor.gradient(
                                    processed_image, kernel_size, kernel_shape
                                )
                            elif op == 'opening':
                                morph_results[op] = morph_ops_processor.opening(
                                    processed_image, kernel_size, kernel_shape
                                )
                            elif op == 'closing':
                                morph_results[op] = morph_ops_processor.closing(
                                    processed_image, kernel_size, kernel_shape
                                )
                            elif op == 'tophat':
                                morph_results[op] = morph_ops_processor.tophat(
                                    processed_image, kernel_size, kernel_shape
                                )
                            elif op == 'blackhat':
                                morph_results[op] = morph_ops_processor.blackhat(
                                    processed_image, kernel_size, kernel_shape
                                )
                            elif op == 'erosion':
                                morph_results[op] = morph_ops_processor.erosion(
                                    processed_image, kernel_size, kernel_shape
                                )
                            elif op == 'dilation':
                                morph_results[op] = morph_ops_processor.dilation(
                                    processed_image, kernel_size, kernel_shape
                                )
                    
                    # Afficher les résultats
                    cols = st.columns(min(len(morph_results), 3))
                    for idx, (op, result) in enumerate(morph_results.items()):
                        with cols[idx % 3]:
                            # Normaliser pour l'affichage
                            display_img = normalize_for_display(result)
                            display_img = ensure_color(display_img)
                            st.image(bgr_to_rgb(display_img), 
                                   caption=op.capitalize(), 
                                   use_container_width=True)
                    
                    st.success(f"✅ {len(morph_results)} opérations appliquées")
                else:
                    st.warning("⚠️ Aucune opération morphologique sélectionnée")
            
            # TAB 3: Segmentation
            with tabs[2]:
                st.subheader("Segmentation de la Lésion")
                
                with st.spinner("Segmentation en cours..."):
                    # Appliquer la méthode de segmentation choisie
                    if seg_method == 'Otsu':
                        mask, segmented = segmenter.otsu_segmentation(processed_image)
                    elif seg_method == 'Multi-Otsu':
                        mask, segmented = segmenter.multi_otsu_segmentation(processed_image)
                    elif seg_method == 'Watershed':
                        mask, segmented = segmenter.watershed_segmentation(processed_image)
                    elif seg_method == 'GrabCut':
                        mask, segmented = segmenter.grabcut_segmentation(processed_image)
                    elif seg_method == 'Seuillage Adaptatif':
                        mask, segmented = segmenter.adaptive_threshold_segmentation(processed_image)
                    elif seg_method == 'Basée Couleur':
                        mask, segmented = segmenter.color_based_segmentation(processed_image)
                    else:  # Hybride
                        mask, segmented = segmenter.hybrid_segmentation(processed_image)
                    
                    # Affiner si demandé
                    if refine_seg:
                        mask = segmenter.refine_segmentation(mask, min_area=min_area)
                        segmented = cv2.bitwise_and(processed_image, processed_image, mask=mask)
                    
                    # Extraire la plus grande lésion
                    mask = segmenter.get_largest_lesion(mask)
                    
                    # Trouver les contours
                    contours = segmenter.find_contours(mask)
                    
                    # Dessiner les contours
                    contoured_image = segmenter.draw_contours(
                        processed_image, contours, color=(0, 255, 0), thickness=2
                    )
                    
                    # Créer une superposition
                    overlay = create_overlay(processed_image, mask, color=(0, 255, 0), alpha=0.3)
                
                # Afficher les résultats
                col_seg1, col_seg2, col_seg3 = st.columns(3)
                
                with col_seg1:
                    st.image(bgr_to_rgb(mask), caption="Masque de Segmentation", 
                           use_container_width=True)
                
                with col_seg2:
                    st.image(bgr_to_rgb(contoured_image), caption="Contours Détectés", 
                           use_container_width=True)
                
                with col_seg3:
                    st.image(bgr_to_rgb(overlay), caption="Superposition", 
                           use_container_width=True)
                
                st.success(f"✅ Segmentation terminée - {len(contours)} lésion(s) détectée(s)")
            
            # TAB 4: Caractéristiques
            with tabs[3]:
                st.subheader("Extraction de Caractéristiques")
                
                if show_features and len(contours) > 0:
                    with st.spinner("Extraction des caractéristiques..."):
                        # Extraire toutes les caractéristiques
                        features = feature_extractor.extract_all_features(image, mask)
                    
                    # Afficher les caractéristiques principales
                    st.markdown("### 📊 Caractéristiques Géométriques")
                    col_f1, col_f2, col_f3, col_f4 = st.columns(4)
                    
                    with col_f1:
                        if 'geo_area' in features:
                            st.metric("Aire", f"{features['geo_area']:.0f} px²")
                    
                    with col_f2:
                        if 'geo_perimeter' in features:
                            st.metric("Périmètre", f"{features['geo_perimeter']:.0f} px")
                    
                    with col_f3:
                        if 'geo_circularity' in features:
                            st.metric("Circularité", f"{features['geo_circularity']:.3f}")
                    
                    with col_f4:
                        if 'geo_solidity' in features:
                            st.metric("Solidité", f"{features['geo_solidity']:.3f}")
                    
                    # Caractéristiques de couleur
                    st.markdown("### 🎨 Caractéristiques de Couleur")
                    col_c1, col_c2, col_c3 = st.columns(3)
                    
                    with col_c1:
                        if 'color_R_mean' in features:
                            st.metric("Rouge (moy.)", f"{features['color_R_mean']:.1f}")
                    
                    with col_c2:
                        if 'color_G_mean' in features:
                            st.metric("Vert (moy.)", f"{features['color_G_mean']:.1f}")
                    
                    with col_c3:
                        if 'color_B_mean' in features:
                            st.metric("Bleu (moy.)", f"{features['color_B_mean']:.1f}")
                    
                    # Score ABCD
                    if calculate_abcd:
                        st.markdown("### 🏥 Score ABCD (Évaluation Mélanome)")
                        abcd_score = feature_extractor.get_abcd_score(features)
                        
                        col_a1, col_a2, col_a3, col_a4, col_a5 = st.columns(5)
                        
                        with col_a1:
                            st.metric("Asymétrie (A)", abcd_score.get('A', 'N/A'))
                        
                        with col_a2:
                            st.metric("Bord (B)", abcd_score.get('B', 'N/A'))
                        
                        with col_a3:
                            st.metric("Couleur (C)", abcd_score.get('C', 'N/A'))
                        
                        with col_a4:
                            st.metric("Diamètre (D)", abcd_score.get('D', 'N/A'))
                        
                        with col_a5:
                            st.metric("Score Total", abcd_score.get('total_score', 'N/A'))
                        
                        # Interprétation
                        interpretation = abcd_score.get('interpretation', '')
                        if 'bénigne' in interpretation.lower():
                            st.success(f"✅ {interpretation}")
                        elif 'suspecte' in interpretation.lower() and 'hautement' not in interpretation.lower():
                            st.warning(f"⚠️ {interpretation}")
                        else:
                            st.error(f"🚨 {interpretation}")
                    
                    # Tableau détaillé des caractéristiques
                    with st.expander("📋 Voir toutes les caractéristiques"):
                        import pandas as pd
                        
                        # Filtrer les caractéristiques non numériques
                        numeric_features = {
                            k: v for k, v in features.items() 
                            if isinstance(v, (int, float, np.number))
                        }
                        
                        df = pd.DataFrame(list(numeric_features.items()), 
                                        columns=['Caractéristique', 'Valeur'])
                        st.dataframe(df, use_container_width=True)
                
                else:
                    st.info("ℹ️ Activez l'extraction de caractéristiques dans la barre latérale")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666;">
        <p>🔬 Système de Diagnostic CAO - Lésions Cutanées | Octobre 2025</p>
        <p><i>Basé sur la morphologie mathématique et le traitement d'images</i></p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
