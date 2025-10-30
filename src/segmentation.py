"""
Module de Segmentation de Lésions Cutanées

Ce module implémente différents algorithmes de segmentation pour
délimiter précisément les lésions cutanées.
"""

import cv2
import numpy as np
from typing import Tuple, Optional, List
from skimage import segmentation, measure
from skimage.filters import threshold_otsu, threshold_multiotsu


class LesionSegmentation:
    """Classe pour la segmentation des lésions cutanées"""
    
    def __init__(self):
        self.segmentation_mask = None
        self.contours = None
    
    def otsu_segmentation(self, image: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Segmentation par seuillage d'Otsu
        
        Args:
            image: Image d'entrée
            
        Returns:
            Tuple (masque binaire, image segmentée)
        """
        # Convertir en niveaux de gris
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Appliquer Otsu
        thresh_value = threshold_otsu(gray)
        binary_mask = gray < thresh_value  # Lésions généralement plus sombres
        
        # Convertir en uint8
        binary_mask = (binary_mask * 255).astype(np.uint8)
        
        # Appliquer le masque
        segmented = cv2.bitwise_and(image, image, mask=binary_mask)
        
        self.segmentation_mask = binary_mask
        return binary_mask, segmented
    
    def multi_otsu_segmentation(self, image: np.ndarray, 
                                classes: int = 3) -> Tuple[np.ndarray, np.ndarray]:
        """
        Segmentation multi-niveaux avec Otsu
        
        Args:
            image: Image d'entrée
            classes: Nombre de classes
            
        Returns:
            Tuple (masque multi-niveaux, image segmentée)
        """
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Multi-Otsu
        thresholds = threshold_multiotsu(gray, classes=classes)
        regions = np.digitize(gray, bins=thresholds)
        
        # Créer un masque pour la région la plus sombre (lésion)
        binary_mask = (regions == 0).astype(np.uint8) * 255
        
        # Appliquer le masque
        segmented = cv2.bitwise_and(image, image, mask=binary_mask)
        
        self.segmentation_mask = binary_mask
        return binary_mask, segmented
    
    def adaptive_threshold_segmentation(self, image: np.ndarray,
                                       block_size: int = 51,
                                       c: int = 10) -> Tuple[np.ndarray, np.ndarray]:
        """
        Segmentation par seuillage adaptatif
        
        Args:
            image: Image d'entrée
            block_size: Taille du voisinage (doit être impair)
            c: Constante soustraite à la moyenne
            
        Returns:
            Tuple (masque binaire, image segmentée)
        """
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Assurer que block_size est impair
        if block_size % 2 == 0:
            block_size += 1
        
        # Seuillage adaptatif
        binary_mask = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, block_size, c
        )
        
        # Appliquer le masque
        segmented = cv2.bitwise_and(image, image, mask=binary_mask)
        
        self.segmentation_mask = binary_mask
        return binary_mask, segmented
    
    def watershed_segmentation(self, image: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Segmentation par ligne de partage des eaux (Watershed)
        
        Args:
            image: Image d'entrée
            
        Returns:
            Tuple (masque des marqueurs, image segmentée)
        """
        # Convertir en niveaux de gris
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
            image = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        
        # Seuillage d'Otsu pour avoir une estimation initiale
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # Nettoyage avec morphologie
        kernel = np.ones((3, 3), np.uint8)
        opening = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=2)
        
        # Dilatation pour obtenir le fond certain
        sure_bg = cv2.dilate(opening, kernel, iterations=3)
        
        # Distance transform pour obtenir le premier plan certain
        dist_transform = cv2.distanceTransform(opening, cv2.DIST_L2, 5)
        _, sure_fg = cv2.threshold(dist_transform, 0.5 * dist_transform.max(), 255, 0)
        sure_fg = np.uint8(sure_fg)
        
        # Région inconnue
        unknown = cv2.subtract(sure_bg, sure_fg)
        
        # Marqueurs
        _, markers = cv2.connectedComponents(sure_fg)
        markers = markers + 1
        markers[unknown == 255] = 0
        
        # Appliquer watershed
        markers = cv2.watershed(image, markers)
        
        # Créer le masque de segmentation
        binary_mask = np.zeros_like(gray)
        binary_mask[markers > 1] = 255
        
        # Appliquer le masque
        segmented = cv2.bitwise_and(image, image, mask=binary_mask)
        
        self.segmentation_mask = binary_mask
        return binary_mask, segmented
    
    def grabcut_segmentation(self, image: np.ndarray,
                            iterations: int = 5) -> Tuple[np.ndarray, np.ndarray]:
        """
        Segmentation par GrabCut
        
        Args:
            image: Image d'entrée
            iterations: Nombre d'itérations
            
        Returns:
            Tuple (masque binaire, image segmentée)
        """
        # Initialiser le rectangle (approximation de la région d'intérêt)
        h, w = image.shape[:2]
        rect = (int(w * 0.1), int(h * 0.1), int(w * 0.8), int(h * 0.8))
        
        # Créer le masque
        mask = np.zeros(image.shape[:2], np.uint8)
        
        # Modèles temporaires
        bgd_model = np.zeros((1, 65), np.float64)
        fgd_model = np.zeros((1, 65), np.float64)
        
        # Appliquer GrabCut
        cv2.grabCut(image, mask, rect, bgd_model, fgd_model, 
                    iterations, cv2.GC_INIT_WITH_RECT)
        
        # Créer le masque binaire
        binary_mask = np.where((mask == 2) | (mask == 0), 0, 1).astype('uint8')
        binary_mask = binary_mask * 255
        
        # Appliquer le masque
        segmented = cv2.bitwise_and(image, image, mask=binary_mask)
        
        self.segmentation_mask = binary_mask
        return binary_mask, segmented
    
    def color_based_segmentation(self, image: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Segmentation basée sur les couleurs dans l'espace HSV
        
        Args:
            image: Image d'entrée (BGR)
            
        Returns:
            Tuple (masque binaire, image segmentée)
        """
        # Convertir en HSV
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Définir les plages pour les lésions (généralement sombres/brunes)
        # Ces valeurs peuvent être ajustées
        lower_lesion = np.array([0, 30, 30])
        upper_lesion = np.array([30, 255, 200])
        
        # Créer le masque
        binary_mask = cv2.inRange(hsv, lower_lesion, upper_lesion)
        
        # Nettoyage morphologique
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_CLOSE, kernel)
        binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_OPEN, kernel)
        
        # Appliquer le masque
        segmented = cv2.bitwise_and(image, image, mask=binary_mask)
        
        self.segmentation_mask = binary_mask
        return binary_mask, segmented
    
    def hybrid_segmentation(self, image: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Segmentation hybride combinant plusieurs méthodes
        
        Args:
            image: Image d'entrée
            
        Returns:
            Tuple (masque binaire, image segmentée)
        """
        # Otsu
        mask1, _ = self.otsu_segmentation(image)
        
        # Couleur
        mask2, _ = self.color_based_segmentation(image)
        
        # Combiner les masques (intersection)
        binary_mask = cv2.bitwise_and(mask1, mask2)
        
        # Nettoyage morphologique
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_CLOSE, kernel)
        
        # Remplir les trous
        contours, _ = cv2.findContours(binary_mask, cv2.RETR_EXTERNAL, 
                                       cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(binary_mask, contours, -1, 255, -1)
        
        # Appliquer le masque
        segmented = cv2.bitwise_and(image, image, mask=binary_mask)
        
        self.segmentation_mask = binary_mask
        return binary_mask, segmented
    
    def find_contours(self, binary_mask: np.ndarray) -> List[np.ndarray]:
        """
        Trouve les contours dans le masque binaire
        
        Args:
            binary_mask: Masque binaire
            
        Returns:
            Liste des contours
        """
        contours, _ = cv2.findContours(
            binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        
        # Trier par aire (du plus grand au plus petit)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)
        
        self.contours = contours
        return contours
    
    def draw_contours(self, image: np.ndarray, contours: List[np.ndarray],
                     color: Tuple[int, int, int] = (0, 255, 0),
                     thickness: int = 2) -> np.ndarray:
        """
        Dessine les contours sur l'image
        
        Args:
            image: Image d'entrée
            contours: Liste des contours
            color: Couleur des contours (BGR)
            thickness: Épaisseur du trait
            
        Returns:
            Image avec contours
        """
        result = image.copy()
        cv2.drawContours(result, contours, -1, color, thickness)
        
        return result
    
    def get_largest_lesion(self, binary_mask: np.ndarray) -> np.ndarray:
        """
        Extrait uniquement la plus grande lésion
        
        Args:
            binary_mask: Masque binaire
            
        Returns:
            Masque de la plus grande lésion
        """
        contours = self.find_contours(binary_mask)
        
        if not contours:
            return binary_mask
        
        # Créer un nouveau masque avec seulement la plus grande lésion
        result = np.zeros_like(binary_mask)
        cv2.drawContours(result, [contours[0]], -1, 255, -1)
        
        return result
    
    def refine_segmentation(self, binary_mask: np.ndarray,
                           min_area: int = 100) -> np.ndarray:
        """
        Affine la segmentation en supprimant les petites régions
        
        Args:
            binary_mask: Masque binaire
            min_area: Aire minimale des régions à conserver
            
        Returns:
            Masque affiné
        """
        # Trouver tous les contours
        contours, _ = cv2.findContours(
            binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        
        # Filtrer par aire
        refined = np.zeros_like(binary_mask)
        for contour in contours:
            if cv2.contourArea(contour) >= min_area:
                cv2.drawContours(refined, [contour], -1, 255, -1)
        
        return refined
