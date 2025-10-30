"""
Module d'Opérations Morphologiques

Ce module implémente les opérations de morphologie mathématique pour
l'analyse des lésions cutanées.
"""

import cv2
import numpy as np
from typing import Tuple, Optional
from skimage import morphology
from skimage.morphology import disk, square, diamond, star


class MorphologicalOperations:
    """Classe pour les opérations morphologiques"""
    
    def __init__(self):
        self.kernel_shapes = {
            'rect': cv2.MORPH_RECT,
            'ellipse': cv2.MORPH_ELLIPSE,
            'cross': cv2.MORPH_CROSS
        }
    
    def get_structuring_element(self, shape: str, size: int) -> np.ndarray:
        """
        Crée un élément structurant
        
        Args:
            shape: Forme de l'élément ('rect', 'ellipse', 'cross', 'disk')
            size: Taille de l'élément
            
        Returns:
            Élément structurant
        """
        if shape == 'disk':
            return disk(size)
        elif shape == 'square':
            return square(size)
        elif shape == 'diamond':
            return diamond(size)
        elif shape == 'star':
            return star(size)
        else:
            return cv2.getStructuringElement(
                self.kernel_shapes.get(shape, cv2.MORPH_RECT),
                (size, size)
            )
    
    def erosion(self, image: np.ndarray, kernel_size: int = 5, 
                shape: str = 'ellipse') -> np.ndarray:
        """
        Applique l'érosion morphologique
        
        Args:
            image: Image d'entrée (niveaux de gris)
            kernel_size: Taille du noyau
            shape: Forme de l'élément structurant
            
        Returns:
            Image érodée
        """
        kernel = self.get_structuring_element(shape, kernel_size)
        
        if len(image.shape) == 3:
            # Pour les images couleur, appliquer canal par canal
            result = np.zeros_like(image)
            for i in range(image.shape[2]):
                result[:, :, i] = cv2.erode(image[:, :, i], kernel)
        else:
            result = cv2.erode(image, kernel)
        
        return result
    
    def dilation(self, image: np.ndarray, kernel_size: int = 5,
                 shape: str = 'ellipse') -> np.ndarray:
        """
        Applique la dilatation morphologique
        
        Args:
            image: Image d'entrée (niveaux de gris)
            kernel_size: Taille du noyau
            shape: Forme de l'élément structurant
            
        Returns:
            Image dilatée
        """
        kernel = self.get_structuring_element(shape, kernel_size)
        
        if len(image.shape) == 3:
            result = np.zeros_like(image)
            for i in range(image.shape[2]):
                result[:, :, i] = cv2.dilate(image[:, :, i], kernel)
        else:
            result = cv2.dilate(image, kernel)
        
        return result
    
    def opening(self, image: np.ndarray, kernel_size: int = 5,
                shape: str = 'ellipse') -> np.ndarray:
        """
        Applique l'ouverture morphologique (érosion suivie de dilatation)
        Utile pour supprimer les petits objets
        
        Args:
            image: Image d'entrée
            kernel_size: Taille du noyau
            shape: Forme de l'élément structurant
            
        Returns:
            Image après ouverture
        """
        kernel = self.get_structuring_element(shape, kernel_size)
        
        if len(image.shape) == 3:
            result = np.zeros_like(image)
            for i in range(image.shape[2]):
                result[:, :, i] = cv2.morphologyEx(
                    image[:, :, i], cv2.MORPH_OPEN, kernel
                )
        else:
            result = cv2.morphologyEx(image, cv2.MORPH_OPEN, kernel)
        
        return result
    
    def closing(self, image: np.ndarray, kernel_size: int = 5,
                shape: str = 'ellipse') -> np.ndarray:
        """
        Applique la fermeture morphologique (dilatation suivie d'érosion)
        Utile pour remplir les petits trous
        
        Args:
            image: Image d'entrée
            kernel_size: Taille du noyau
            shape: Forme de l'élément structurant
            
        Returns:
            Image après fermeture
        """
        kernel = self.get_structuring_element(shape, kernel_size)
        
        if len(image.shape) == 3:
            result = np.zeros_like(image)
            for i in range(image.shape[2]):
                result[:, :, i] = cv2.morphologyEx(
                    image[:, :, i], cv2.MORPH_CLOSE, kernel
                )
        else:
            result = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel)
        
        return result
    
    def gradient(self, image: np.ndarray, kernel_size: int = 5,
                 shape: str = 'ellipse') -> np.ndarray:
        """
        Calcule le gradient morphologique (dilatation - érosion)
        Utile pour détecter les contours
        
        Args:
            image: Image d'entrée
            kernel_size: Taille du noyau
            shape: Forme de l'élément structurant
            
        Returns:
            Gradient morphologique
        """
        kernel = self.get_structuring_element(shape, kernel_size)
        
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        gradient = cv2.morphologyEx(gray, cv2.MORPH_GRADIENT, kernel)
        
        return gradient
    
    def tophat(self, image: np.ndarray, kernel_size: int = 9,
               shape: str = 'ellipse') -> np.ndarray:
        """
        Applique le Top-Hat (image - ouverture)
        Utile pour extraire les petites structures claires
        
        Args:
            image: Image d'entrée
            kernel_size: Taille du noyau
            shape: Forme de l'élément structurant
            
        Returns:
            Transformation Top-Hat
        """
        kernel = self.get_structuring_element(shape, kernel_size)
        
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        tophat = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, kernel)
        
        return tophat
    
    def blackhat(self, image: np.ndarray, kernel_size: int = 9,
                 shape: str = 'ellipse') -> np.ndarray:
        """
        Applique le Black-Hat (fermeture - image)
        Utile pour extraire les petites structures sombres
        
        Args:
            image: Image d'entrée
            kernel_size: Taille du noyau
            shape: Forme de l'élément structurant
            
        Returns:
            Transformation Black-Hat
        """
        kernel = self.get_structuring_element(shape, kernel_size)
        
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        blackhat = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, kernel)
        
        return blackhat
    
    def morphological_reconstruction(self, marker: np.ndarray, 
                                     mask: np.ndarray) -> np.ndarray:
        """
        Reconstruction morphologique
        
        Args:
            marker: Image marqueur
            mask: Image masque
            
        Returns:
            Image reconstruite
        """
        reconstructed = morphology.reconstruction(marker, mask, method='dilation')
        return (reconstructed * 255).astype(np.uint8)
    
    def remove_small_objects(self, binary_image: np.ndarray, 
                            min_size: int = 50) -> np.ndarray:
        """
        Supprime les petits objets d'une image binaire
        
        Args:
            binary_image: Image binaire
            min_size: Taille minimale des objets à conserver
            
        Returns:
            Image binaire nettoyée
        """
        # Convertir en booléen
        binary = binary_image > 0
        
        # Supprimer les petits objets
        cleaned = morphology.remove_small_objects(binary, min_size=min_size)
        
        return (cleaned * 255).astype(np.uint8)
    
    def fill_holes(self, binary_image: np.ndarray) -> np.ndarray:
        """
        Remplit les trous dans une image binaire
        
        Args:
            binary_image: Image binaire
            
        Returns:
            Image avec trous remplis
        """
        # Inverser l'image
        inverted = 255 - binary_image
        
        # Trouver les contours
        contours, _ = cv2.findContours(
            inverted, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        
        # Remplir les contours
        filled = binary_image.copy()
        cv2.drawContours(filled, contours, -1, 255, -1)
        
        return filled
    
    def skeletonize(self, binary_image: np.ndarray) -> np.ndarray:
        """
        Squelettisation de l'image binaire
        
        Args:
            binary_image: Image binaire
            
        Returns:
            Squelette de l'image
        """
        binary = binary_image > 0
        skeleton = morphology.skeletonize(binary)
        
        return (skeleton * 255).astype(np.uint8)
    
    def apply_morphological_pipeline(self, image: np.ndarray,
                                    operations: list = None) -> dict:
        """
        Applique un pipeline d'opérations morphologiques
        
        Args:
            image: Image d'entrée
            operations: Liste des opérations à appliquer
            
        Returns:
            Dictionnaire avec toutes les étapes
        """
        if operations is None:
            operations = ['gradient', 'opening', 'closing', 'tophat', 'blackhat']
        
        results = {'original': image.copy()}
        
        for op in operations:
            if op == 'erosion':
                results[op] = self.erosion(image)
            elif op == 'dilation':
                results[op] = self.dilation(image)
            elif op == 'opening':
                results[op] = self.opening(image)
            elif op == 'closing':
                results[op] = self.closing(image)
            elif op == 'gradient':
                results[op] = self.gradient(image)
            elif op == 'tophat':
                results[op] = self.tophat(image)
            elif op == 'blackhat':
                results[op] = self.blackhat(image)
        
        return results
