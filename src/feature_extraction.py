"""
Module d'Extraction de Caractéristiques

Ce module extrait les caractéristiques morphologiques et géométriques
des lésions cutanées segmentées.
"""

import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional
from skimage import measure


class FeatureExtractor:
    """Classe pour l'extraction de caractéristiques des lésions"""
    
    def __init__(self):
        self.features = {}
    
    def extract_geometric_features(self, binary_mask: np.ndarray,
                                   contour: np.ndarray) -> Dict:
        """
        Extrait les caractéristiques géométriques
        
        Args:
            binary_mask: Masque binaire de la lésion
            contour: Contour de la lésion
            
        Returns:
            Dictionnaire de caractéristiques géométriques
        """
        features = {}
        
        # Aire
        features['area'] = cv2.contourArea(contour)
        
        # Périmètre
        features['perimeter'] = cv2.arcLength(contour, True)
        
        # Circularité (4π × Aire / Périmètre²)
        if features['perimeter'] > 0:
            features['circularity'] = (4 * np.pi * features['area']) / (features['perimeter'] ** 2)
        else:
            features['circularity'] = 0
        
        # Rectangle englobant
        x, y, w, h = cv2.boundingRect(contour)
        features['bounding_box'] = {'x': x, 'y': y, 'width': w, 'height': h}
        
        # Ratio d'aspect
        if h > 0:
            features['aspect_ratio'] = w / h
        else:
            features['aspect_ratio'] = 0
        
        # Extent (rapport entre l'aire du contour et l'aire du rectangle englobant)
        rect_area = w * h
        if rect_area > 0:
            features['extent'] = features['area'] / rect_area
        else:
            features['extent'] = 0
        
        # Ellipse ajustée
        if len(contour) >= 5:
            ellipse = cv2.fitEllipse(contour)
            features['ellipse'] = {
                'center': ellipse[0],
                'axes': ellipse[1],
                'angle': ellipse[2]
            }
            
            # Excentricité de l'ellipse
            major_axis = max(ellipse[1])
            minor_axis = min(ellipse[1])
            if major_axis > 0:
                features['eccentricity'] = np.sqrt(1 - (minor_axis / major_axis) ** 2)
            else:
                features['eccentricity'] = 0
        
        # Solidité (rapport entre l'aire du contour et l'aire de l'enveloppe convexe)
        hull = cv2.convexHull(contour)
        hull_area = cv2.contourArea(hull)
        if hull_area > 0:
            features['solidity'] = features['area'] / hull_area
        else:
            features['solidity'] = 0
        
        # Moments
        moments = cv2.moments(contour)
        features['moments'] = moments
        
        # Centroïde
        if moments['m00'] > 0:
            cx = int(moments['m10'] / moments['m00'])
            cy = int(moments['m01'] / moments['m00'])
            features['centroid'] = (cx, cy)
        else:
            features['centroid'] = (0, 0)
        
        return features
    
    def extract_color_features(self, image: np.ndarray, 
                              binary_mask: np.ndarray) -> Dict:
        """
        Extrait les caractéristiques de couleur
        
        Args:
            image: Image originale (BGR)
            binary_mask: Masque de la lésion
            
        Returns:
            Dictionnaire de caractéristiques de couleur
        """
        features = {}
        
        # Créer un masque pour la région de la lésion
        lesion_region = cv2.bitwise_and(image, image, mask=binary_mask)
        
        # Pixels de la lésion
        lesion_pixels = image[binary_mask > 0]
        
        if len(lesion_pixels) > 0:
            # Statistiques BGR
            for i, channel in enumerate(['B', 'G', 'R']):
                channel_pixels = lesion_pixels[:, i]
                features[f'{channel}_mean'] = np.mean(channel_pixels)
                features[f'{channel}_std'] = np.std(channel_pixels)
                features[f'{channel}_min'] = np.min(channel_pixels)
                features[f'{channel}_max'] = np.max(channel_pixels)
            
            # Convertir en HSV
            hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            hsv_lesion = hsv_image[binary_mask > 0]
            
            # Statistiques HSV
            for i, channel in enumerate(['H', 'S', 'V']):
                channel_pixels = hsv_lesion[:, i]
                features[f'{channel}_mean'] = np.mean(channel_pixels)
                features[f'{channel}_std'] = np.std(channel_pixels)
            
            # Couleur dominante
            dominant_color = np.median(lesion_pixels, axis=0).astype(int)
            features['dominant_color_BGR'] = tuple(dominant_color)
        
        return features
    
    def extract_texture_features(self, image: np.ndarray,
                                binary_mask: np.ndarray) -> Dict:
        """
        Extrait les caractéristiques de texture
        
        Args:
            image: Image en niveaux de gris
            binary_mask: Masque de la lésion
            
        Returns:
            Dictionnaire de caractéristiques de texture
        """
        features = {}
        
        # Convertir en niveaux de gris si nécessaire
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Région de la lésion
        lesion_region = gray[binary_mask > 0]
        
        if len(lesion_region) > 0:
            # Entropie
            hist, _ = np.histogram(lesion_region, bins=256, range=(0, 256))
            hist = hist / hist.sum()
            hist = hist[hist > 0]  # Éviter log(0)
            features['entropy'] = -np.sum(hist * np.log2(hist))
            
            # Variance locale
            features['variance'] = np.var(lesion_region)
            
            # Homogénéité (basée sur l'écart-type)
            features['homogeneity'] = 1 / (1 + np.std(lesion_region))
        
        return features
    
    def extract_border_features(self, contour: np.ndarray) -> Dict:
        """
        Extrait les caractéristiques du bord
        
        Args:
            contour: Contour de la lésion
            
        Returns:
            Dictionnaire de caractéristiques du bord
        """
        features = {}
        
        if len(contour) > 0:
            # Rugosité du bord
            hull = cv2.convexHull(contour)
            hull_perimeter = cv2.arcLength(hull, True)
            contour_perimeter = cv2.arcLength(contour, True)
            
            if hull_perimeter > 0:
                features['border_roughness'] = contour_perimeter / hull_perimeter
            else:
                features['border_roughness'] = 1.0
            
            # Défauts de convexité
            hull = cv2.convexHull(contour, returnPoints=False)
            if len(hull) > 3 and len(contour) > 3:
                defects = cv2.convexityDefects(contour, hull)
                if defects is not None:
                    features['num_convexity_defects'] = len(defects)
                    
                    # Profondeur moyenne des défauts
                    depths = defects[:, 0, 3] / 256.0
                    features['mean_defect_depth'] = np.mean(depths)
                    features['max_defect_depth'] = np.max(depths)
                else:
                    features['num_convexity_defects'] = 0
                    features['mean_defect_depth'] = 0
                    features['max_defect_depth'] = 0
        
        return features
    
    def calculate_asymmetry(self, binary_mask: np.ndarray,
                          contour: np.ndarray) -> Dict:
        """
        Calcule l'asymétrie de la lésion (critère A de ABCD)
        
        Args:
            binary_mask: Masque binaire de la lésion
            contour: Contour de la lésion
            
        Returns:
            Dictionnaire avec les scores d'asymétrie
        """
        features = {}
        
        # Trouver l'axe principal via l'ellipse ajustée
        if len(contour) >= 5:
            ellipse = cv2.fitEllipse(contour)
            center = tuple(map(int, ellipse[0]))
            angle = ellipse[2]
            
            # Créer deux demi-masques (horizontal et vertical)
            h, w = binary_mask.shape
            
            # Asymétrie horizontale
            left_half = binary_mask[:, :w//2]
            right_half = binary_mask[:, w//2:]
            right_half_flipped = cv2.flip(right_half, 1)
            
            # Redimensionner si nécessaire
            if left_half.shape != right_half_flipped.shape:
                min_w = min(left_half.shape[1], right_half_flipped.shape[1])
                left_half = left_half[:, :min_w]
                right_half_flipped = right_half_flipped[:, :min_w]
            
            diff_h = cv2.absdiff(left_half, right_half_flipped)
            asymmetry_h = np.sum(diff_h > 0) / np.sum(binary_mask > 0) if np.sum(binary_mask > 0) > 0 else 0
            
            # Asymétrie verticale
            top_half = binary_mask[:h//2, :]
            bottom_half = binary_mask[h//2:, :]
            bottom_half_flipped = cv2.flip(bottom_half, 0)
            
            if top_half.shape != bottom_half_flipped.shape:
                min_h = min(top_half.shape[0], bottom_half_flipped.shape[0])
                top_half = top_half[:min_h, :]
                bottom_half_flipped = bottom_half_flipped[:min_h, :]
            
            diff_v = cv2.absdiff(top_half, bottom_half_flipped)
            asymmetry_v = np.sum(diff_v > 0) / np.sum(binary_mask > 0) if np.sum(binary_mask > 0) > 0 else 0
            
            features['asymmetry_horizontal'] = asymmetry_h
            features['asymmetry_vertical'] = asymmetry_v
            features['asymmetry_score'] = (asymmetry_h + asymmetry_v) / 2
        
        return features
    
    def extract_all_features(self, image: np.ndarray,
                           binary_mask: np.ndarray) -> Dict:
        """
        Extrait toutes les caractéristiques
        
        Args:
            image: Image originale
            binary_mask: Masque de la lésion
            
        Returns:
            Dictionnaire complet de caractéristiques
        """
        all_features = {}
        
        # Trouver le contour principal
        contours, _ = cv2.findContours(
            binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        
        if contours:
            # Prendre le plus grand contour
            contour = max(contours, key=cv2.contourArea)
            
            # Caractéristiques géométriques
            geometric = self.extract_geometric_features(binary_mask, contour)
            all_features.update({f'geo_{k}': v for k, v in geometric.items()})
            
            # Caractéristiques de couleur
            color = self.extract_color_features(image, binary_mask)
            all_features.update({f'color_{k}': v for k, v in color.items()})
            
            # Caractéristiques de texture
            texture = self.extract_texture_features(image, binary_mask)
            all_features.update({f'texture_{k}': v for k, v in texture.items()})
            
            # Caractéristiques du bord
            border = self.extract_border_features(contour)
            all_features.update({f'border_{k}': v for k, v in border.items()})
            
            # Asymétrie
            asymmetry = self.calculate_asymmetry(binary_mask, contour)
            all_features.update({f'asym_{k}': v for k, v in asymmetry.items()})
        
        self.features = all_features
        return all_features
    
    def get_abcd_score(self, features: Dict) -> Dict:
        """
        Calcule le score ABCD pour l'évaluation des mélanomes
        A: Asymétrie, B: Bord, C: Couleur, D: Diamètre
        
        Args:
            features: Dictionnaire de caractéristiques
            
        Returns:
            Dictionnaire avec les scores ABCD
        """
        abcd = {}
        
        # A - Asymétrie (0-2 points)
        if 'asym_asymmetry_score' in features:
            asym_score = features['asym_asymmetry_score']
            if asym_score < 0.1:
                abcd['A'] = 0
            elif asym_score < 0.3:
                abcd['A'] = 1
            else:
                abcd['A'] = 2
        
        # B - Bord (0-2 points)
        if 'border_border_roughness' in features:
            roughness = features['border_border_roughness']
            if roughness < 1.1:
                abcd['B'] = 0
            elif roughness < 1.3:
                abcd['B'] = 1
            else:
                abcd['B'] = 2
        
        # C - Couleur (0-2 points) - Basé sur la variance des couleurs
        if 'color_R_std' in features and 'color_G_std' in features and 'color_B_std' in features:
            color_variance = (features['color_R_std'] + features['color_G_std'] + features['color_B_std']) / 3
            if color_variance < 20:
                abcd['C'] = 0
            elif color_variance < 40:
                abcd['C'] = 1
            else:
                abcd['C'] = 2
        
        # D - Diamètre (0-2 points) - Basé sur l'aire
        if 'geo_area' in features:
            # Estimer le diamètre à partir de l'aire
            diameter = 2 * np.sqrt(features['geo_area'] / np.pi)
            if diameter < 6:  # mm (en pixels, à calibrer)
                abcd['D'] = 0
            elif diameter < 10:
                abcd['D'] = 1
            else:
                abcd['D'] = 2
        
        # Score total
        abcd['total_score'] = sum(abcd.values())
        
        # Interprétation
        if abcd['total_score'] <= 2:
            abcd['interpretation'] = "Lésion bénigne"
        elif abcd['total_score'] <= 4:
            abcd['interpretation'] = "Lésion suspecte"
        else:
            abcd['interpretation'] = "Lésion hautement suspecte (consulter un dermatologue)"
        
        return abcd
