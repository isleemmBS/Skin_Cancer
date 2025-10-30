# Quick Start Guide

## 🚀 Démarrage Rapide (macOS/Linux)

### Option 1 : Script automatique (recommandé)

```bash
chmod +x start.sh
./start.sh
```

Ce script va automatiquement :
1. ✅ Vérifier Python
2. 📦 Créer l'environnement virtuel
3. 📥 Installer les dépendances
4. 🧪 Tester le système
5. 🚀 Lancer l'application

---

### Option 2 : Installation manuelle

#### 1. Créer l'environnement virtuel

```bash
python3 -m venv venv
source venv/bin/activate
```

#### 2. Installer les dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### 3. Tester le système

```bash
python test_system.py
```

#### 4. Lancer l'application

```bash
streamlit run app.py
```

---

## 🪟 Windows

### PowerShell

```powershell
# Créer l'environnement virtuel
python -m venv venv
venv\Scripts\Activate.ps1

# Installer les dépendances
pip install --upgrade pip
pip install -r requirements.txt

# Tester
python test_system.py

# Lancer
streamlit run app.py
```

---

## 📱 Utilisation

1. **Ouvrez votre navigateur** → `http://localhost:8501`

2. **Uploadez une image** (JPG, PNG)

3. **Configurez les paramètres** dans la barre latérale

4. **Visualisez les résultats** dans les 4 onglets :
   - Prétraitement
   - Morphologie
   - Segmentation
   - Caractéristiques

---

## ⚠️ En cas de problème

### Erreur d'import de modules

```bash
pip install --force-reinstall -r requirements.txt
```

### Streamlit ne démarre pas

```bash
pip install --upgrade streamlit
```

### Permission denied (start.sh)

```bash
chmod +x start.sh
```

---

## 📚 Documentation complète

- **GUIDE.md** : Guide complet d'utilisation
- **README.md** : Documentation technique
- **test_system.py** : Script de test

---

## 🎓 Prochaines étapes

Une fois le système fonctionnel, vous pourrez :

1. ✅ Tester avec vos propres images
2. 📊 Analyser les résultats
3. ⚙️ Ajuster les paramètres
4. 🤖 Intégrer un modèle de Deep Learning (future extension)

---

**Besoin d'aide ?** Consultez le GUIDE.md pour des instructions détaillées.
