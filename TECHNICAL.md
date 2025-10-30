# Documentation Technique pour Développeurs

## 🏗️ Architecture du Système

### Vue d'ensemble

```
┌─────────────────────────────────────────────────────────────┐
│                     Interface Streamlit                      │
│                        (app.py)                              │
└─────────────────────────────────────────────────────────────┘
                              │
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    Modules de Traitement                     │
├─────────────────────────────────────────────────────────────┤
│  1. Prétraitement (preprocessing.py)                        │
│     └─ Suppression poils, contraste, bruit                  │
│                                                               │
│  2. Morphologie (morphology.py)                             │
│     └─ Opérations morphologiques mathématiques              │
│                                                               │
│  3. Segmentation (segmentation.py)                          │
│     └─ Détection et délimitation des lésions                │
│                                                               │
│  4. Extraction de Caractéristiques (feature_extraction.py)  │
│     └─ Analyse morphologique et score ABCD                   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                  Utilitaires (utils/)                        │
│              └─ Fonctions d'aide pour images                │
└─────────────────────────────────────────────────────────────┘
```

## 📦 Structure des Modules

### 1. `src/preprocessing.py`

**Classe principale:** `ImagePreprocessor`

**Méthodes:**
```python
load_image(image: np.ndarray) -> np.ndarray
remove_hair(image: np.ndarray, kernel_size: int) -> np.ndarray
enhance_contrast(image: np.ndarray, method: str) -> np.ndarray
reduce_noise(image: np.ndarray, method: str) -> np.ndarray
normalize_colors(image: np.ndarray) -> np.ndarray
preprocess_pipeline(image: np.ndarray, **kwargs) -> dict
```

**Algorithmes utilisés:**
- **Suppression de poils:** Blackhat morphologique + Inpainting
- **Amélioration de contraste:** CLAHE (Contrast Limited Adaptive Histogram Equalization)
- **Réduction de bruit:** Filtre bilatéral
- **Normalisation:** Normalisation min-max par canal

### 2. `src/morphology.py`

**Classe principale:** `MorphologicalOperations`

**Méthodes de base:**
```python
erosion(image, kernel_size, shape) -> np.ndarray
dilation(image, kernel_size, shape) -> np.ndarray
opening(image, kernel_size, shape) -> np.ndarray
closing(image, kernel_size, shape) -> np.ndarray
```

**Méthodes avancées:**
```python
gradient(image, kernel_size, shape) -> np.ndarray
tophat(image, kernel_size, shape) -> np.ndarray
blackhat(image, kernel_size, shape) -> np.ndarray
morphological_reconstruction(marker, mask) -> np.ndarray
```

**Éléments structurants disponibles:**
- `rect`: Rectangle
- `ellipse`: Ellipse
- `cross`: Croix
- `disk`: Disque
- `square`: Carré
- `diamond`: Diamant
- `star`: Étoile

### 3. `src/segmentation.py`

**Classe principale:** `LesionSegmentation`

**Méthodes de segmentation:**

| Méthode | Description | Cas d'usage |
|---------|-------------|-------------|
| `otsu_segmentation` | Seuillage d'Otsu | Lésions bien contrastées |
| `multi_otsu_segmentation` | Multi-niveaux | Multiples régions |
| `adaptive_threshold_segmentation` | Seuillage adaptatif | Éclairage non uniforme |
| `watershed_segmentation` | Ligne de partage des eaux | Lésions complexes |
| `grabcut_segmentation` | GrabCut | Séparation fond/avant-plan |
| `color_based_segmentation` | Basée couleur (HSV) | Lésions colorées |
| `hybrid_segmentation` | Combinaison de méthodes | **Recommandé** |

**Méthodes utilitaires:**
```python
find_contours(binary_mask) -> List[np.ndarray]
draw_contours(image, contours, color, thickness) -> np.ndarray
get_largest_lesion(binary_mask) -> np.ndarray
refine_segmentation(binary_mask, min_area) -> np.ndarray
```

### 4. `src/feature_extraction.py`

**Classe principale:** `FeatureExtractor`

**Catégories de caractéristiques:**

#### Géométriques
```python
{
    'area': float,              # Aire en pixels
    'perimeter': float,         # Périmètre
    'circularity': float,       # 4π × Aire / Périmètre²
    'solidity': float,          # Aire / Aire enveloppe convexe
    'aspect_ratio': float,      # Largeur / Hauteur
    'eccentricity': float,      # Excentricité de l'ellipse
    'extent': float,            # Aire / Aire rectangle englobant
}
```

#### Couleur
```python
{
    'R_mean', 'G_mean', 'B_mean': float,  # Moyennes RGB
    'R_std', 'G_std', 'B_std': float,     # Écarts-types RGB
    'H_mean', 'S_mean', 'V_mean': float,  # Moyennes HSV
}
```

#### Texture
```python
{
    'entropy': float,           # Entropie de l'histogramme
    'variance': float,          # Variance locale
    'homogeneity': float,       # Homogénéité
}
```

#### Bord
```python
{
    'border_roughness': float,          # Rugosité du bord
    'num_convexity_defects': int,       # Nombre de défauts de convexité
    'mean_defect_depth': float,         # Profondeur moyenne des défauts
}
```

#### Asymétrie
```python
{
    'asymmetry_horizontal': float,      # Asymétrie horizontale
    'asymmetry_vertical': float,        # Asymétrie verticale
    'asymmetry_score': float,           # Score global
}
```

**Score ABCD:**
```python
get_abcd_score(features: Dict) -> Dict
# Retourne:
{
    'A': int,                   # Asymétrie (0-2)
    'B': int,                   # Bord (0-2)
    'C': int,                   # Couleur (0-2)
    'D': int,                   # Diamètre (0-2)
    'total_score': int,         # Score total (0-8)
    'interpretation': str       # Interprétation clinique
}
```

## 🔄 Flux de Données

### Pipeline Typique

```python
# 1. Chargement
image = cv2.imread('lesion.jpg')

# 2. Prétraitement
preprocessor = ImagePreprocessor()
results = preprocessor.preprocess_pipeline(image)
processed = results['final']

# 3. Segmentation
segmenter = LesionSegmentation()
mask, segmented = segmenter.hybrid_segmentation(processed)
mask = segmenter.get_largest_lesion(mask)

# 4. Extraction de caractéristiques
extractor = FeatureExtractor()
features = extractor.extract_all_features(image, mask)
abcd = extractor.get_abcd_score(features)

# 5. Résultats
print(f"Score ABCD: {abcd['total_score']}")
print(f"Interprétation: {abcd['interpretation']}")
```

## 🎨 Formats d'Image

### Formats supportés
- **Entrée:** JPG, JPEG, PNG
- **Format interne:** BGR (OpenCV)
- **Format affichage:** RGB (Matplotlib, Streamlit)

### Conversion
```python
from utils.image_utils import bgr_to_rgb, rgb_to_bgr

# Pour affichage
rgb_image = bgr_to_rgb(opencv_image)

# Pour traitement OpenCV
bgr_image = rgb_to_bgr(display_image)
```

## 🧪 Tests et Validation

### Tester l'installation
```bash
python test_system.py
```

### Tester un module spécifique
```python
# Test prétraitement
from src.preprocessing import ImagePreprocessor
import numpy as np

test_image = np.random.randint(0, 255, (256, 256, 3), dtype=np.uint8)
preprocessor = ImagePreprocessor()
result = preprocessor.preprocess_pipeline(test_image)
assert 'final' in result
```

## 🔧 Extension et Personnalisation

### Ajouter une nouvelle méthode de segmentation

```python
# Dans src/segmentation.py

def custom_segmentation(self, image: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """
    Votre méthode de segmentation personnalisée
    
    Args:
        image: Image d'entrée (BGR)
        
    Returns:
        Tuple (masque binaire, image segmentée)
    """
    # Votre algorithme ici
    mask = your_algorithm(image)
    segmented = cv2.bitwise_and(image, image, mask=mask)
    
    self.segmentation_mask = mask
    return mask, segmented
```

### Ajouter de nouvelles caractéristiques

```python
# Dans src/feature_extraction.py

def extract_custom_features(self, image: np.ndarray, 
                           binary_mask: np.ndarray) -> Dict:
    """
    Extrait des caractéristiques personnalisées
    
    Args:
        image: Image originale
        binary_mask: Masque de la lésion
        
    Returns:
        Dictionnaire de caractéristiques
    """
    features = {}
    
    # Calculer vos caractéristiques
    features['custom_feature'] = calculate_custom_feature(image, binary_mask)
    
    return features
```

### Modifier le pipeline de prétraitement

```python
# Dans src/preprocessing.py

def custom_preprocessing_step(self, image: np.ndarray) -> np.ndarray:
    """
    Étape de prétraitement personnalisée
    
    Args:
        image: Image d'entrée
        
    Returns:
        Image traitée
    """
    # Votre traitement
    result = your_processing(image)
    return result

# Ajouter à preprocess_pipeline
def preprocess_pipeline(self, image: np.ndarray, 
                       custom_step: bool = False, **kwargs) -> dict:
    # ...
    if custom_step:
        current_image = self.custom_preprocessing_step(current_image)
        results['custom'] = current_image
    # ...
```

## 🐛 Débogage

### Activer les logs détaillés

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Dans votre code
logger.debug(f"Image shape: {image.shape}")
logger.info("Prétraitement terminé")
```

### Visualiser les étapes intermédiaires

```python
import matplotlib.pyplot as plt

def debug_visualize(images_dict):
    """Visualise plusieurs images"""
    n = len(images_dict)
    fig, axes = plt.subplots(1, n, figsize=(5*n, 5))
    
    for ax, (title, img) in zip(axes, images_dict.items()):
        ax.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        ax.set_title(title)
        ax.axis('off')
    
    plt.show()

# Utilisation
debug_visualize({
    'Original': image,
    'Processed': processed,
    'Mask': mask
})
```

## 📊 Performance

### Optimisations

1. **Réduire la taille d'image:**
```python
image = resize_image(image, max_size=600)  # Au lieu de 800
```

2. **Utiliser moins d'opérations morphologiques:**
```python
# Sélectionner uniquement les opérations nécessaires
morph_ops = ['gradient', 'closing']  # Au lieu de toutes
```

3. **Méthode de segmentation rapide:**
```python
# Otsu est plus rapide que Watershed/GrabCut
mask, _ = segmenter.otsu_segmentation(image)
```

### Mesures de performance

```python
import time

start = time.time()
# Votre code
end = time.time()

print(f"Temps d'exécution: {end - start:.2f}s")
```

## 🔐 Sécurité et Confidentialité

### Données médicales

- ❌ **Ne stockez PAS** les images uploadées
- ❌ **Ne transmettez PAS** les données à des serveurs externes
- ✅ **Utilisez** le traitement local uniquement
- ✅ **Anonymisez** les métadonnées si nécessaire

### Validation des entrées

```python
def validate_image(image):
    """Valide une image d'entrée"""
    if image is None:
        raise ValueError("Image vide")
    
    if len(image.shape) != 3:
        raise ValueError("Image doit être en couleur")
    
    if image.shape[0] > 4000 or image.shape[1] > 4000:
        raise ValueError("Image trop grande")
    
    return True
```

## 📚 Références Scientifiques

### Morphologie Mathématique
- Serra, J. (1982). Image Analysis and Mathematical Morphology
- Soille, P. (2003). Morphological Image Analysis

### Segmentation d'Images
- Otsu, N. (1979). A threshold selection method from gray-level histograms
- Rother, C., et al. (2004). GrabCut: Interactive foreground extraction

### Analyse de Lésions Cutanées
- Stolz, W., et al. (1994). ABCD rule of dermatoscopy
- Argenziano, G., et al. (2003). Dermoscopy of pigmented skin lesions

## 🤝 Contribution

Pour contribuer au projet:

1. **Créer une branche**
```bash
git checkout -b feature/nouvelle-fonctionnalite
```

2. **Suivre les conventions de code**
- PEP 8 pour Python
- Docstrings Google style
- Type hints

3. **Ajouter des tests**
```python
def test_nouvelle_fonction():
    # Test unitaire
    assert nouvelle_fonction(input) == expected_output
```

4. **Documenter**
- Mettre à jour ce fichier
- Ajouter des commentaires dans le code
- Créer des exemples d'utilisation

---

**Dernière mise à jour:** Octobre 2025  
**Version:** 1.0.0
