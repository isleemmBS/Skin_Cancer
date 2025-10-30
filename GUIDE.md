# Guide d'Installation et d'Utilisation
## Système de Détection et Segmentation de Lésions Cutanées

---

## 🚀 Installation

### Prérequis
- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)

### Étape 1 : Cloner ou télécharger le projet

```bash
cd /Users/macbook/Desktop/peau
```

### Étape 2 : Créer un environnement virtuel (recommandé)

```bash
# Sur macOS/Linux
python3 -m venv venv
source venv/bin/activate

# Sur Windows
python -m venv venv
venv\Scripts\activate
```

### Étape 3 : Installer les dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

⏱️ **Note** : L'installation peut prendre quelques minutes selon votre connexion internet.

---

## 📱 Lancer l'Application

Une fois les dépendances installées, lancez l'application avec :

```bash
streamlit run app.py
```

L'application s'ouvrira automatiquement dans votre navigateur par défaut à l'adresse :
```
http://localhost:8501
```

---

## 🎯 Utilisation de l'Interface

### 1. Upload d'Image
- Cliquez sur le bouton "Browse files" ou glissez-déposez une image
- Formats supportés : **JPG, JPEG, PNG**
- Taille recommandée : < 5 MB

### 2. Configuration des Paramètres (Barre Latérale)

#### **Prétraitement**
- ✅ **Suppression des poils** : Élimine les artefacts pileux
- ✅ **Réduction du bruit** : Filtre le bruit de l'image
- ✅ **Amélioration du contraste** : Utilise CLAHE
- ✅ **Normalisation** : Normalise les couleurs

#### **Morphologie Mathématique**
- **Opérations disponibles** :
  - `gradient` : Détection des contours
  - `opening` : Suppression des petits objets
  - `closing` : Remplissage des trous
  - `tophat` : Extraction de structures claires
  - `blackhat` : Extraction de structures sombres
  - `erosion` : Réduction des objets
  - `dilation` : Expansion des objets

- **Taille du noyau** : Contrôle l'intensité de l'opération
- **Forme du noyau** : ellipse, rect, cross, disk

#### **Segmentation**
- **Méthodes disponibles** :
  - `Hybride` : Combine plusieurs méthodes (recommandé)
  - `Otsu` : Seuillage automatique
  - `Multi-Otsu` : Segmentation multi-niveaux
  - `Watershed` : Ligne de partage des eaux
  - `GrabCut` : Segmentation interactive
  - `Seuillage Adaptatif` : Seuillage local
  - `Basée Couleur` : Segmentation par couleur

- **Affiner la segmentation** : Supprime les petites régions
- **Aire minimale** : Taille minimale des régions à conserver

#### **Caractéristiques**
- ✅ **Extraire les caractéristiques** : Analyse morphologique
- ✅ **Calculer le score ABCD** : Évaluation du risque de mélanome

### 3. Visualisation des Résultats

L'application affiche 4 onglets :

#### **📋 Onglet 1 : Prétraitement**
- Visualisation de chaque étape de prétraitement
- Comparaison avant/après

#### **🔬 Onglet 2 : Morphologie**
- Résultats des opérations morphologiques sélectionnées
- Affichage en grille

#### **🎯 Onglet 3 : Segmentation**
- Masque binaire de la lésion
- Contours détectés (en vert)
- Superposition sur l'image originale

#### **📊 Onglet 4 : Caractéristiques**
- **Caractéristiques Géométriques** :
  - Aire, Périmètre
  - Circularité, Solidité
  - Ratio d'aspect, Excentricité

- **Caractéristiques de Couleur** :
  - Moyennes RGB/HSV
  - Couleur dominante

- **Score ABCD** :
  - **A** : Asymétrie (0-2 points)
  - **B** : Bord (0-2 points)
  - **C** : Couleur (0-2 points)
  - **D** : Diamètre (0-2 points)
  - **Total** : Interprétation du risque

#### **Interprétation du Score ABCD** :
- **0-2 points** : Lésion bénigne ✅
- **3-4 points** : Lésion suspecte ⚠️
- **5-8 points** : Lésion hautement suspecte 🚨

---

## 📂 Structure des Fichiers

```
peau/
├── app.py                      # Application principale
├── requirements.txt            # Dépendances Python
├── README.md                   # Documentation
├── GUIDE.md                    # Ce fichier
├── .streamlit/
│   └── config.toml            # Configuration Streamlit
├── src/
│   ├── __init__.py
│   ├── preprocessing.py        # Prétraitement
│   ├── morphology.py          # Opérations morphologiques
│   ├── segmentation.py        # Segmentation
│   └── feature_extraction.py # Extraction de caractéristiques
├── utils/
│   ├── __init__.py
│   └── image_utils.py         # Utilitaires
└── data/
    └── sample_images/         # Images d'exemple
```

---

## 🔧 Dépannage

### Problème : L'application ne démarre pas

**Solution** :
```bash
# Vérifier l'installation de Streamlit
pip show streamlit

# Réinstaller si nécessaire
pip install --upgrade streamlit
```

### Problème : Erreur d'import de modules

**Solution** :
```bash
# Réinstaller toutes les dépendances
pip install --force-reinstall -r requirements.txt
```

### Problème : Image non chargée

**Vérifications** :
- Format de fichier supporté (JPG, PNG, JPEG)
- Taille du fichier < 10 MB
- Fichier non corrompu

---

## 🎨 Personnalisation

### Modifier les couleurs

Éditez `.streamlit/config.toml` :

```toml
[theme]
primaryColor = "#1f77b4"        # Couleur principale
backgroundColor = "#ffffff"      # Fond
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
```

---

## 📚 Concepts Techniques

### Morphologie Mathématique
Science qui étudie la forme et la structure des objets dans les images.

**Opérations de base** :
- **Érosion** : Réduit les objets clairs
- **Dilatation** : Élargit les objets clairs
- **Ouverture** : Érosion suivie de dilatation (supprime petits objets)
- **Fermeture** : Dilatation suivie d'érosion (remplit petits trous)

### Segmentation d'Images
Processus de partition d'une image en régions homogènes.

**Méthodes implémentées** :
- **Seuillage d'Otsu** : Trouve automatiquement le seuil optimal
- **Watershed** : Traite l'image comme une surface topographique
- **GrabCut** : Utilise les graphes pour segmenter

### Score ABCD
Méthode clinique d'évaluation des lésions pigmentées :
- **A**symétrie
- **B**ord (irrégularité)
- **C**ouleur (variation)
- **D**iamètre (taille)

---

## ⚠️ Avertissements Importants

1. **Usage Médical** : Ce système est un outil d'assistance, pas un dispositif médical certifié
2. **Diagnostic Professionnel** : Consultez toujours un dermatologue qualifié
3. **Données Sensibles** : Les images ne sont pas stockées ni transmises
4. **Précision** : Les résultats dépendent de la qualité de l'image

---

## 🔄 Mise à Jour

Pour mettre à jour les dépendances :

```bash
pip install --upgrade -r requirements.txt
```

---

## 📞 Support

Pour toute question ou problème, vérifiez :
1. La documentation technique (README.md)
2. Les logs dans le terminal
3. La console du navigateur (F12)

---

## 🎓 Ressources Additionnelles

- **OpenCV** : https://docs.opencv.org/
- **scikit-image** : https://scikit-image.org/
- **Streamlit** : https://docs.streamlit.io/

---

**Dernière mise à jour** : Octobre 2025
