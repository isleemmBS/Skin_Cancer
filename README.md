# Système de Détection et Segmentation de Lésions Cutanées

## 📋 Description du Projet

Ce projet développe un système de **diagnostic médical assisté par ordinateur (CAO)** pour la dermatologie, utilisant la morphologie mathématique pour détecter et segmenter automatiquement les lésions cutanées suspectes (notamment les mélanomes).

## 🎯 Objectifs

- **Détection précoce** des lésions cutanées suspectes
- **Segmentation automatique** des zones anormales
- **Support au diagnostic** médical pour les dermatologues
- **Analyse objective et rapide** des images dermatoscopiques

## 🔬 Approche Technique

### Morphologie Mathématique
Le système exploite la forme et structure des objets dans l'image via des opérations morphologiques :
- Érosion
- Dilatation
- Ouverture
- Fermeture
- Gradient morphologique
- Top-hat et Bottom-hat

### Pipeline de Traitement
1. **Prétraitement**
   - Suppression des artefacts (poils, bruit)
   - Amélioration du contraste
   - Normalisation des couleurs

2. **Segmentation**
   - Détection des contours des lésions
   - Délimitation précise des zones suspectes
   - Extraction des régions d'intérêt

3. **Post-traitement**
   - Mise en évidence des régions d'intérêt
   - Extraction de caractéristiques morphologiques

## 🚀 Installation

```bash
# Cloner le repository
cd peau

# Installer les dépendances
pip install -r requirements.txt
```

## 💻 Utilisation

### Lancer l'interface Streamlit

```bash
streamlit run app.py
```

L'application s'ouvrira dans votre navigateur par défaut.

### Utilisation de l'Interface

1. **Télécharger une image** dermatoscopique (formats supportés: JPG, PNG, JPEG)
2. **Configurer les paramètres** de traitement dans la barre latérale
3. **Visualiser les résultats** :
   - Image originale
   - Étapes de prétraitement
   - Opérations morphologiques appliquées
   - Segmentation finale
   - Caractéristiques extraites

## 📁 Structure du Projet

```
peau/
├── app.py                          # Interface Streamlit principale
├── src/
│   ├── __init__.py
│   ├── preprocessing.py            # Module de prétraitement
│   ├── morphology.py               # Opérations morphologiques
│   ├── segmentation.py             # Algorithmes de segmentation
│   └── feature_extraction.py      # Extraction de caractéristiques
├── utils/
│   ├── __init__.py
│   └── image_utils.py              # Utilitaires pour les images
├── data/
│   └── sample_images/              # Images d'exemple
├── requirements.txt                # Dépendances Python
└── README.md                       # Documentation
```

## 🔧 Technologies Utilisées

- **Python 3.8+**
- **OpenCV** : Traitement d'images
- **NumPy** : Calculs numériques
- **scikit-image** : Morphologie mathématique
- **Streamlit** : Interface utilisateur web
- **Matplotlib** : Visualisation
- **Pillow** : Manipulation d'images

## 📊 Fonctionnalités

- ✅ Upload d'images dermatoscopiques
- ✅ Prétraitement automatique (suppression de poils, amélioration du contraste)
- ✅ Application d'opérations morphologiques
- ✅ Segmentation automatique des lésions
- ✅ Visualisation interactive des résultats
- ✅ Extraction de caractéristiques morphologiques
- 🔄 Classification par Deep Learning (future extension)

## 📝 Licence

Ce projet est développé à des fins éducatives et de recherche.

## ⚠️ Avertissement Médical

Ce système est un **outil d'assistance** et ne remplace pas l'expertise d'un dermatologue qualifié. Toute décision médicale doit être prise par un professionnel de santé.

## 👥 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à ouvrir des issues ou des pull requests.

---

**Date de création** : Octobre 2025
