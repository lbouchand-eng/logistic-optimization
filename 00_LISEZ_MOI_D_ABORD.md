# 🚀 LISEZ-MOI D'ABORD

**Ce fichier explique comment pousser ton projet sur GitHub en 5 minutes.**

---

## ⚡ TL;DR (Très Rapide)

```bash
# Windows PowerShell:
.\PUSH_TO_GITHUB.ps1

# Ou manuellement (tous OS):
git init
git add .
git commit -m "Initial commit: D4B 2026"
git remote add origin https://github.com/lbouchand-eng/logistic-optimization.git
git branch -M main
git push -u origin main
```

---

## 📋 Checklist Avant de Pousser

Avant d'exécuter le script, assure-toi que :

- [ ] Tu as un compte GitHub (https://github.com/signup)
- [ ] Tu as créé un repo GitHub vide nommé `logistic-optimization`
- [ ] Tu as Git installé (`git --version` pour vérifier)
- [ ] Tu es dans le bon répertoire : `Logistic Optimization with AI\V2`

---

## 🎯 Étapes pour Créer le Repo GitHub

### Étape 1: Créer un repo GitHub

1. Va sur https://github.com/new
2. **Repository name:** `logistic-optimization`
3. **Description:** "MSc1 supply chain optimization using LP/MIP - Albert School"
4. **Visibility:** Public (ou Private si préféré)
5. **DO NOT** initialiser avec README
6. Clique **"Create repository"**

### Étape 2: Copie l'URL du repo

Après création, tu verras une page qui dit :

```
git remote add origin https://github.com/YOUR_USERNAME/logistic-optimization.git
git branch -M main
git push -u origin main
```

**Copie l'URL complète** (tu en auras besoin dans la prochaine étape)

---

## 🚀 Pousser le Code

### Option 1: Script Automatique (Recommandé)

**Sur Windows (PowerShell):**
```bash
cd "e:\Ecole\Albert School\MSc1 2025-2026\Logistic Optimization with AI\V2"
.\PUSH_TO_GITHUB.ps1
```

**Sur Mac/Linux (Bash):**
```bash
cd "~/path/to/Logistic Optimization with AI/V2"
bash PUSH_TO_GITHUB.sh
```

Puis suis les instructions (colle l'URL du repo quand demandé).

### Option 2: Manuellement

```bash
# Navigate to project directory
cd "e:\Ecole\Albert School\MSc1 2025-2026\Logistic Optimization with AI\V2"

# Initialize git
git init

# Add all files
git add .

# Verify (should NOT show venv/, __pycache__)
git status

# Create commit
git commit -m "Initial commit: D4B 2026 Logistics Optimization project"

# Add remote (replace with YOUR repo URL)
git remote add origin https://github.com/YOUR_USERNAME/logistic-optimization.git

# Set branch to main
git branch -M main

# Push to GitHub
git push -u origin main
```

Tu seras demandé pour ton **GitHub username** et **password** (ou Personal Access Token).

---

## ✅ Vérification

Après avoir poussé, tu devrais voir :

```
Enumerating objects: 45, done.
Counting objects: 100% (45/45), done.
...
 * [new branch]      main -> main
Branch 'main' set up to track remote branch 'main' from 'origin'.
```

---

## 🎉 C'est Fait!

Ton repo est maintenant sur GitHub! 

**URL:** `https://github.com/YOUR_USERNAME/logistic-optimization`

**Partage ce lien avec ton équipe.** 

Ils pourront alors :
1. Cloner le repo : `git clone https://github.com/YOUR_USERNAME/logistic-optimization.git`
2. Lire le README.md
3. Suivre le QUICKSTART.md
4. Exécuter le projet en 5 minutes

---

## 📚 Après Avoir Poussé

1. **Lire [README.md](README.md)** — Aperçu complet du projet
2. **Lire [INDEX.md](INDEX.md)** — Guide de navigation de la documentation
3. **Lire [QUICKSTART.md](QUICKSTART.md)** — Comment exécuter pour la première fois
4. **Partager le lien** avec ton équipe

---

## ⚠️ Dépannage

### "fatal: not a git repository"
```bash
git init
# Puis réessaie
```

### "Permission denied"
- Assure-toi que tu es loggé sur GitHub
- Utilise HTTPS (pas SSH) : `https://github.com/...`
- Ou configure SSH keys : https://docs.github.com/en/authentication/connecting-to-github-with-ssh

### ".gitignore non fonctionnel"
```bash
git rm --cached filename
git commit -m "Remove filename from tracking"
```

### Le script PowerShell ne s'exécute pas
```bash
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# Puis réessaie
```

---

## 🤝 Pour Ton Équipe

Après avoir poussé, dis-leur :

> **"Le projet est prêt sur GitHub!"**
>
> **Lien:** `https://github.com/YOUR_USERNAME/logistic-optimization`
>
> **Comment démarrer:**
> 1. Clone le repo : `git clone https://github.com/YOUR_USERNAME/logistic-optimization.git`
> 2. Lis [README.md](README.md) (5 min)
> 3. Suis [QUICKSTART.md](QUICKSTART.md) (5 min)
> 4. Exécute : `python scenario_modeling.py`
>
> **Questions?** Vérifiez [INDEX.md](INDEX.md) pour la navigation.

---

## 📖 Documentation Incluse

Tout le nécessaire pour que ton équipe comprenne et étende le projet:

| Document | Contenu |
|----------|---------|
| **README.md** | Aperçu + résultats + démarrage rapide |
| **QUICKSTART.md** | Exécution en 5 minutes |
| **SETUP.md** | Installation détaillée |
| **ARCHITECTURE.md** | Explication technique complète |
| **CONTRIBUTING.md** | Comment étendre le projet |
| **GITHUB_SETUP.md** | Configuration GitHub |
| **INDEX.md** | Navigation de la documentation |
| **presentation_outline.md** | Diapositives Marp (14 slides) |

---

## ✨ Ce Qui Est Inclus

✅ 4 scripts Python optimisés (phases 1-4)
✅ Données d'entrée (Data2026.xlsx)
✅ 8 fichiers de documentation
✅ Configuration Git (.gitignore)
✅ Outline présentation (Marp)
✅ Scripts de push (Bash + PowerShell)
✅ Structure de sortie (prête pour première exécution)

---

## 🎯 Résultat Final

Tes camarades pourront :
- Cloner en 30 secondes
- Installer en 2 minutes
- Exécuter en 5 minutes
- Comprendre l'architecture en 30 minutes
- Modifier/étendre en 1-2 heures

**Temps total par personne: ~1 heure pour être productif** ✓

---

## 🚀 Maintenant?

**Execute le script de push:**

Windows:
```bash
.\PUSH_TO_GITHUB.ps1
```

Mac/Linux:
```bash
bash PUSH_TO_GITHUB.sh
```

**Puis partage le lien avec ton équipe!** 🎉

---

**Besoin d'aide?** 
- Lis [GITHUB_SETUP.md](GITHUB_SETUP.md) pour plus de détails
- Lis [README.md](README.md) pour aperçu du projet
- Lis [INDEX.md](INDEX.md) pour trouver ce que tu cherches

**C'est prêt!** ✅
