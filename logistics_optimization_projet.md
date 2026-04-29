# Projet — Supply Chain & Operations Optimization with AI(s)
**Cours Albert School × Mines Paris-PSL — D4B 2026**
Intervenants : Mohamed LONGOU (Supply Chain Team Manager) & Marie DAVENNE (Optimization Consultant)

---

## 1. Contexte du cours

Le cours couvre l'optimisation de la chaîne logistique (Supply Chain) par la modélisation mathématique et les outils d'IA prescriptive (Operations Research / Linear Programming).

La Supply Chain est définie comme un réseau d'entités interconnectées (fournisseurs, usines/plateformes, entrepôts, distributeurs, clients) impliquées dans la production et la distribution de biens. Elle est à la fois **interconnectée** et **conflictuelle** : chaque acteur (transport, logistique, achats, production…) optimise son propre périmètre, ce qui ne produit pas une solution globale optimale.

Le cours suit une **échelle de maturité analytique en 4 niveaux** :

| Niveau | Type d'IA | Objectif |
|--------|-----------|----------|
| 1 | Master Data | Organiser, nettoyer, structurer les données |
| 2 | Descriptive IA | Explorer, créer des KPIs, détecter des problèmes |
| 3 | Predictive IA | Prévoir la demande, anticiper les ruptures |
| 4 | **Prescriptive IA** | **Construire et automatiser des décisions optimales** |

Le projet porte sur le niveau 4 : **IA Prescriptive via l'Operations Research (programmation linéaire / MIP)**.

---

## 2. Problème Business — Conception de Réseau Stratégique

### Description
On modélise une supply chain en **3 échelons** :

```
Fournisseurs (Suppliers) → Plateformes de production → Clients
      F1 (Pologne), F2 (France)        PTF 1–4              C1–C10 (France/Espagne)
```

### Données disponibles (fichier `Data2026.xlsx`)

| Onglet | Contenu |
|--------|---------|
| `Site's location` | Nom, type, ville, coordonnées GPS, pays de chaque site (2 fournisseurs, 4 plateformes, ~15 clients) |
| `Product` | 2 matières premières (A, B) + 3 produits finis (P1, P2, P3) |
| `Suppliers` | Coût d'achat (€/u) et capacité max de chaque fournisseur par matière |
| `Plateform` | Coût de production (€/u), capacité max, coût d'ouverture (€) par plateforme |
| `Process` | Quantité de matière première A et B nécessaire pour produire chaque produit fini sur chaque plateforme |
| `Customers Demand` | Demande de chaque client par produit fini |
| `Transport cost` | Coût de transport (€/u) entre plateformes et clients (distance à vol d'oiseau, mode camion) |
| `Base line` | Flux actuels de la supply chain (situation de référence) |

### Formulation mathématique

**Variables de décision :**
- $x_{p,i,j}$ : quantité du produit $p$ transportée de la plateforme $i$ vers le client $j$
- $y_{m,s,i}$ : quantité de matière $m$ expédiée du fournisseur $s$ vers la plateforme $i$

**Fonction objectif globale (minimisation des coûts) :**

$$\min \sum_p \sum_j \sum_i x_{p,i,j} \times (T_{i,j} + P_{p,i}) + \sum_m \sum_i \sum_s y_{m,s,i} \times (T_{s,i} + C_{m,s})$$

**Contraintes :**
- Satisfaction de la demande client : $\forall p, \forall j,\ \sum_i x_{p,i,j} \geq D_{p,j}$
- Capacité de production : $\forall p, \forall i,\ \sum_j x_{p,i,j} \leq C_{p,i}$
- Satisfaction de la demande en matières premières : $\forall m, \forall i,\ \sum_s y_{m,s,i} \geq \sum_p \sum_j x_{p,i,j} \times q_{p,m}$
- Capacité d'expédition fournisseur : $\forall m, \forall s,\ \sum_i y_{m,s,i} \leq C_{m,s}$

---

## 3. Ce qu'il faut réaliser

Le projet suit la **méthodologie d'étude stratégique en 4 phases** et doit être rendu sous forme d'une **présentation de 10 à 20 slides**.

### Phase 1 — Data Gathering & Validation
- Charger et explorer les données du fichier `Data2026.xlsx`
- Valider le périmètre : sites, coûts, produits, clients
- Visualiser le réseau sur une carte interactive (Folium) avec fournisseurs, plateformes, clients
- Définir les **KPIs** de comparaison des scénarios (coût total, coût par type, km parcourus, taux de service…)
- Présenter des statistiques descriptives sur la demande et les flux

### Phase 2 — Digital Twin Modeling (Modèle de référence / Baseline)
- Modéliser la **baseline** (situation actuelle) en programmation linéaire avec PuLP
- Recréer les flux actuels (onglet `Base line`) via des contraintes de forçage
- Valider que le modèle reproduit bien la réalité avant toute optimisation
- Implémenter les deux sous-problèmes séparément puis le **problème global** :
  - **Downstream** : optimisation plateforme → clients
  - **Upstream** : optimisation fournisseurs → plateformes (avec couplage via les besoins en matières premières)
  - **Global** : optimisation conjointe des deux flux

### Phase 3 — Scénarios & Analyse
Modéliser et comparer plusieurs scénarios (selon les pistes évoquées en cours) :

| Scénario | Description |
|----------|-------------|
| Baseline | Situation actuelle (référence) |
| Baseline optimisée | Optimisation globale upstream + downstream sans changer le réseau |
| **Network design** | Trouver les **4 meilleures plateformes** parmi les candidates (ouverture/fermeture possible) en intégrant les coûts fixes d'ouverture |
| Green field | Scénario sans contrainte d'emplacement — maximisation des économies théoriques |
| Bruxelles fermé | Fermeture forcée de PTF 3 (Bruxelles) — impact sur les flux et coûts |
| Break point | Jusqu'à quel % d'augmentation du prix du fournisseur polonais (F1) les flux restent-ils inchangés ? |

Pour chaque scénario, comparer :
- Coût total et coût par type (transport, production, achat)
- Volumes par site
- Levier d'optimisation quantifié
- Cost-to-serve (coût par client, par produit)

### Phase 4 — Recommandation & Déploiement
- Définir le **scénario cible**
- Présenter le business case (CAPEX / OPEX, économies réalisées)
- Retroplanning de déploiement
- Analyse de robustesse / sensibilité

---

## 4. Toolbox Python

| Librairie | Usage |
|-----------|-------|
| `PuLP` | Modélisation et résolution de programmes linéaires (LP/MIP) |
| `Pandas` | Chargement et manipulation des données Excel |
| `Folium` | Cartes géographiques interactives (visualisation du réseau) |
| `Matplotlib` | Graphiques de comparaison de scénarios |
| `NetworkX` | Représentation en graphe des flux logistiques |
| `Haversine` | Calcul de distances à vol d'oiseau entre deux points GPS |

```python
# Installation
pip install pulp pandas folium matplotlib networkx
```

---

## 5. Structure recommandée du livrable (10–20 slides)

1. Contexte & objectifs
2. Périmètre & données (validation)
3. Visualisation du réseau (carte Folium)
4. KPIs retenus
5. Formulation mathématique du modèle
6. Baseline — résultats et validation
7. Scénario : Baseline optimisée
8. Scénario : Network design (4 plateformes)
9. Scénario : Green field
10. Scénario : Bruxelles fermé
11. Scénario : Break point (sensibilité prix F1)
12. Comparaison synthétique des scénarios
13. Scénario cible & recommandation
14. Business case & déploiement
