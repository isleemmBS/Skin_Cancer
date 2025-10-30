"""
Module de Prétraitement d'Images Dermatologiques

Ce module contient les fonctions pour le prétraitement des images de lésions cutanées,
incluant la suppression des artefacts, l'amélioration du contraste, et la normalisation.
"""

import cv2
import numpy as np
from typing import Tuple, Optional
from skimage import exposure


class ImagePreprocessor:
    """Classe pour le prétraitement des images dermatologiques"""
    
    def __init__(self):
        self.original_image = None
        self.processed_image = None
    
    def load_image(self, image: np.ndarray) -> np.ndarray:
        """
        Charge et prépare l'image pour le traitement
        
        Args:
            image: Image numpy array (BGR ou RGB)
            
        Returns:
            Image prétraitée
        """
        self.original_image = image.copy()
        return image
    
    def remove_hair(self, image: np.ndarray, kernel_size: int = 17) -> np.ndarray:
        """
        Supprime les poils de l'image en utilisant un filtre morphologique
        
        Args:
            image: Image d'entrée
            kernel_size: Taille du noyau pour le blackhat
            
        Returns:
            Image sans poils
        """
        # Convertir en niveaux de gris
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Créer un élément structurant linéaire
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (kernel_size, kernel_size))
        
        # Appliquer le blackhat pour détecter les poils
        blackhat = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, kernel)
        
        # Seuillage pour créer un masque des poils
        _, hair_mask = cv2.threshold(blackhat, 10, 255, cv2.THRESH_BINARY)
        
        # Inpainting pour remplir les zones de poils
        result = cv2.inpaint(image, hair_mask, 3, cv2.INPAINT_TELEA)
        
        return result
    
    def enhance_contrast(self, image: np.ndarray, method: str = 'clahe') -> np.ndarray:
        """
        Améliore le contraste de l'image
        
        Args:
            image: Image d'entrée
            method: Méthode d'amélioration ('clahe', 'histogram', 'adaptive')
            
        Returns:
            Image avec contraste amélioré
        """
        if method == 'clahe':
            # CLAHE (Contrast Limited Adaptive Histogram Equalization)
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            
            enhanced = cv2.merge([l, a, b])
            enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
            
        elif method == 'histogram':
            # Égalisation d'histogramme simple
            ycrcb = cv2.cvtColor(image, cv2.COLOR_BGR2YCrCb)
            ycrcb[:, :, 0] = cv2.equalizeHist(ycrcb[:, :, 0])
            enhanced = cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2BGR)
            
        elif method == 'adaptive':
            # Égalisation adaptative
            enhanced = exposure.equalize_adapthist(image, clip_limit=0.03)
            enhanced = (enhanced * 255).astype(np.uint8)
        else:
            enhanced = image
            
        return enhanced
    
    def reduce_noise(self, image: np.ndarray, method: str = 'bilateral') -> np.ndarray:
        """
        Réduit le bruit dans l'image
        
        Args:
            image: Image d'entrée
            method: Méthode de réduction de bruit ('bilateral', 'gaussian', 'median')
            
        Returns:
            Image débruitée
        """
        if method == 'bilateral':
            denoised = cv2.bilateralFilter(image, 9, 75, 75)
        elif method == 'gaussian':
            denoised = cv2.GaussianBlur(image, (5, 5), 0)
        elif method == 'median':
            denoised = cv2.medianBlur(image, 5)
        else:
            denoised = image
            
        return denoised
    
    def normalize_colors(self, image: np.ndarray) -> np.ndarray:
        """
        Normalise les couleurs de l'image
        
        Args:
            image: Image d'entrée
            
        Returns:
            Image avec couleurs normalisées
        """
        # Normalisation par canal
        normalized = np.zeros_like(image, dtype=np.float32)
        
        for i in range(3):
            channel = image[:, :, i].astype(np.float32)
            channel = (channel - channel.min()) / (channel.max() - channel.min() + 1e-8)
            normalized[:, :, i] = channel * 255
        
        return normalized.astype(np.uint8)
    
    def extract_lesion_region(self, image: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Extrait approximativement la région de la lésion
        
        Args:
            image: Image d'entrée
            
        Returns:
            Tuple (masque de la région, image masquée)
        """
        # Convertir en HSV pour meilleure séparation
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Définir les seuils pour la peau
        lower_skin = np.array([0, 20, 70], dtype=np.uint8)
        upper_skin = np.array([20, 255, 255], dtype=np.uint8)
        
        # Créer un masque
        mask = cv2.inRange(hsv, lower_skin, upper_skin)
        
        # Opérations morphologiques pour nettoyer le masque
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        # Appliquer le masque
        result = cv2.bitwise_and(image, image, mask=mask)
        
        return mask, result
    
    def preprocess_pipeline(self, 
                           image: np.ndarray,
                           remove_hair: bool = True,
                           enhance_contrast: bool = True,
                           reduce_noise: bool = True,
                           normalize: bool = True) -> dict:
        """
        Pipeline complet de prétraitement
        
        Args:
            image: Image d'entrée
            remove_hair: Appliquer la suppression de poils
            enhance_contrast: Appliquer l'amélioration de contraste
            reduce_noise: Appliquer la réduction de bruit
            normalize: Appliquer la normalisation
            
        Returns:
            Dictionnaire avec les étapes intermédiaires et l'image finale
        """
        results = {'original': image.copy()}
        current_image = image.copy()
        
        if remove_hair:
            current_image = self.remove_hair(current_image)
            results['hair_removed'] = current_image.copy()
        
        if reduce_noise:
            current_image = self.reduce_noise(current_image, method='bilateral')
            results['denoised'] = current_image.copy()
        
        if enhance_contrast:
            current_image = self.enhance_contrast(current_image, method='clahe')
            results['contrast_enhanced'] = current_image.copy()
        
        if normalize:
            current_image = self.normalize_colors(current_image)
            results['normalized'] = current_image.copy()
        
        results['final'] = current_image
        self.processed_image = current_image
        
        return results


def resize_image(image: np.ndarray, max_size: int = 800) -> np.ndarray:
    """
    Redimensionne l'image en gardant le ratio d'aspect
    
    Args:
        image: Image d'entrée
        max_size: Taille maximale (largeur ou hauteur)
        
    Returns:
        Image redimensionnée
    """
    h, w = image.shape[:2]
    
    if max(h, w) > max_size:
        if h > w:
            new_h = max_size
            new_w = int(w * (max_size / h))
        else:
            new_w = max_size
            new_h = int(h * (max_size / w))
        
        resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
        return resized
    
    return image
