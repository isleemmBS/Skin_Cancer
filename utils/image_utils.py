"""
Utilitaires pour le traitement d'images
"""

import cv2
import numpy as np
from PIL import Image
from typing import Tuple, Optional
import io


def load_image_from_upload(uploaded_file) -> Optional[np.ndarray]:
    """
    Charge une image depuis un fichier uploadé (Streamlit)
    
    Args:
        uploaded_file: Fichier uploadé via Streamlit
        
    Returns:
        Image numpy array (BGR) ou None
    """
    try:
        # Lire les bytes
        bytes_data = uploaded_file.read()
        
        # Convertir en array numpy
        nparr = np.frombuffer(bytes_data, np.uint8)
        
        # Décoder l'image
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        return image
    except Exception as e:
        print(f"Erreur lors du chargement de l'image: {e}")
        return None


def bgr_to_rgb(image: np.ndarray) -> np.ndarray:
    """
    Convertit une image BGR en RGB
    
    Args:
        image: Image BGR
        
    Returns:
        Image RGB
    """
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def rgb_to_bgr(image: np.ndarray) -> np.ndarray:
    """
    Convertit une image RGB en BGR
    
    Args:
        image: Image RGB
        
    Returns:
        Image BGR
    """
    return cv2.cvtColor(image, cv2.COLOR_RGB2BGR)


def create_overlay(image: np.ndarray, mask: np.ndarray,
                   color: Tuple[int, int, int] = (0, 255, 0),
                   alpha: float = 0.5) -> np.ndarray:
    """
    Crée une superposition colorée sur l'image originale
    
    Args:
        image: Image originale
        mask: Masque binaire
        color: Couleur de superposition (RGB)
        alpha: Transparence (0-1)
        
    Returns:
        Image avec superposition
    """
    overlay = image.copy()
    
    # Créer un masque coloré
    colored_mask = np.zeros_like(image)
    colored_mask[mask > 0] = color
    
    # Fusionner avec l'image
    result = cv2.addWeighted(overlay, 1 - alpha, colored_mask, alpha, 0)
    
    return result


def concatenate_images(images: list, axis: int = 1) -> np.ndarray:
    """
    Concatène plusieurs images
    
    Args:
        images: Liste d'images
        axis: Axe de concaténation (0=vertical, 1=horizontal)
        
    Returns:
        Image concaténée
    """
    # Trouver la taille maximale
    if axis == 1:  # Horizontal
        max_height = max([img.shape[0] for img in images])
        
        # Redimensionner toutes les images à la même hauteur
        resized_images = []
        for img in images:
            if img.shape[0] != max_height:
                ratio = max_height / img.shape[0]
                new_width = int(img.shape[1] * ratio)
                resized = cv2.resize(img, (new_width, max_height))
                resized_images.append(resized)
            else:
                resized_images.append(img)
        
        return np.concatenate(resized_images, axis=1)
    
    else:  # Vertical
        max_width = max([img.shape[1] for img in images])
        
        # Redimensionner toutes les images à la même largeur
        resized_images = []
        for img in images:
            if img.shape[1] != max_width:
                ratio = max_width / img.shape[1]
                new_height = int(img.shape[0] * ratio)
                resized = cv2.resize(img, (max_width, new_height))
                resized_images.append(resized)
            else:
                resized_images.append(img)
        
        return np.concatenate(resized_images, axis=0)


def add_text_to_image(image: np.ndarray, text: str,
                     position: Tuple[int, int] = (10, 30),
                     font_scale: float = 1.0,
                     color: Tuple[int, int, int] = (255, 255, 255),
                     thickness: int = 2) -> np.ndarray:
    """
    Ajoute du texte sur l'image
    
    Args:
        image: Image
        text: Texte à ajouter
        position: Position du texte (x, y)
        font_scale: Échelle de la police
        color: Couleur du texte (RGB)
        thickness: Épaisseur du texte
        
    Returns:
        Image avec texte
    """
    result = image.copy()
    
    # Ajouter un fond noir pour le texte
    (text_width, text_height), _ = cv2.getTextSize(
        text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness
    )
    
    cv2.rectangle(result,
                 (position[0] - 5, position[1] - text_height - 5),
                 (position[0] + text_width + 5, position[1] + 5),
                 (0, 0, 0), -1)
    
    # Ajouter le texte
    cv2.putText(result, text, position,
               cv2.FONT_HERSHEY_SIMPLEX, font_scale,
               color, thickness)
    
    return result


def create_side_by_side(image1: np.ndarray, image2: np.ndarray,
                       title1: str = "", title2: str = "") -> np.ndarray:
    """
    Crée une vue côte à côte de deux images avec titres
    
    Args:
        image1: Première image
        image2: Deuxième image
        title1: Titre de la première image
        title2: Titre de la deuxième image
        
    Returns:
        Images côte à côte
    """
    # Ajouter les titres
    if title1:
        image1 = add_text_to_image(image1, title1)
    if title2:
        image2 = add_text_to_image(image2, title2)
    
    # Concaténer
    return concatenate_images([image1, image2], axis=1)


def normalize_for_display(image: np.ndarray) -> np.ndarray:
    """
    Normalise une image pour l'affichage
    
    Args:
        image: Image à normaliser
        
    Returns:
        Image normalisée (0-255)
    """
    if image.dtype != np.uint8:
        # Normaliser entre 0 et 255
        normalized = cv2.normalize(image, None, 0, 255, cv2.NORM_MINMAX)
        return normalized.astype(np.uint8)
    return image


def ensure_color(image: np.ndarray) -> np.ndarray:
    """
    Assure que l'image est en couleur (3 canaux)
    
    Args:
        image: Image
        
    Returns:
        Image couleur
    """
    if len(image.shape) == 2:
        return cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    return image


def get_image_stats(image: np.ndarray) -> dict:
    """
    Calcule les statistiques de l'image
    
    Args:
        image: Image
        
    Returns:
        Dictionnaire de statistiques
    """
    stats = {
        'shape': image.shape,
        'dtype': str(image.dtype),
        'min': float(np.min(image)),
        'max': float(np.max(image)),
        'mean': float(np.mean(image)),
        'std': float(np.std(image))
    }
    
    if len(image.shape) == 3:
        stats['channels'] = image.shape[2]
    else:
        stats['channels'] = 1
    
    return stats
