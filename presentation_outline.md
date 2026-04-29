---
marp: true
theme: default
paginate: true
title: "D4B 2026 — Supply Chain Optimization with Prescriptive AI"
author: "Albert School × Mines Paris-PSL — MSc1"
---

<!--
  SLIDE DECK OUTLINE — D4B 2026 Supply Chain Optimization
  =========================================================
  This file is the content source for the final 14-slide presentation.
  All numbers are drawn from the live optimization model (PuLP/CBC, April 2026).

  To generate slides:
    - Marp CLI:   npx @marp-team/marp-cli presentation_outline.md -o slides.pdf
    - VS Code:    Marp for VS Code extension
    - Ask Claude: "Convert this outline to a PowerPoint / Google Slides deck"

  Instructors : Mohamed LONGOU & Marie DAVENNE
  Course      : Supply Chain & Operations Optimization with AI(s) — D4B 2026
-->

---

# SLIDE 1 — Cover

**Supply Chain Optimization with Prescriptive AI**
D4B 2026 — Réseau Logistique Stratégique

Albert School × Mines Paris-PSL — MSc1

*Mohamed LONGOU | Marie DAVENNE*

> Visual suggestion: network map overview (network_global.html → screenshot)

---

# SLIDE 2 — Contexte & Objectifs

## Problème Business

Optimiser le **réseau logistique** d'une supply chain 3 échelons pour minimiser les coûts totaux annuels.

```
Fournisseurs → Plateformes de production → Clients
F1 (Poznan, PL)    PTF1 Lyon              C1–C15
F2 (Marseille)     PTF2 Amiens         France / Belgique / Espagne
                   PTF3 Bruxelles
                   PTF4 Barcelone
```

## Approche

Niveau 4 de maturité analytique : **IA Prescriptive**
→ Programmation linéaire (LP) et entière mixte (MIP) via PuLP

## Périmètre

- 2 fournisseurs, 4 plateformes, 15 clients
- 2 matières premières (A, B) + 4 produits finis (P1–P4)
- Demande totale : **6 112 unités**

---

# SLIDE 3 — Données & Validation (Phase 1)

## Fichier Data2026.xlsx — 8 onglets validés ✓

| Onglet | Contenu | Statut |
|--------|---------|--------|
| Site's location | 21 sites avec coordonnées GPS | ✓ OK |
| Product | 2 matières + 4 produits finis | ✓ OK |
| Suppliers | F1 (Pologne, pas cher) vs F2 (Marseille, cher) | ✓ OK |
| Plateform | Capacités + coûts fixes d'ouverture | ✓ OK |
| Process | BOM par plateforme et produit | ✓ OK |
| Customers Demand | 6 112 unités de demande totale | ✓ OK |
| Transport cost | Coûts €/unité PTF→Client | ✓ OK |
| Base line | Flux actuels (référence) | ✓ OK |

**Aucun problème qualité détecté** (pas de valeur négative, pas de NaN)

> Visual suggestion: bar chart of demand by product / client

---

# SLIDE 4 — Visualisation du Réseau

## Réseau actuel (S1 Baseline)

> Visual: screenshot de `outputs/maps/scenario_1_baseline.html`
> Montrer les flux colorés par origine (rouge = F1, bleu = F2)

**Points clés visibles sur la carte :**
- F1 Poznan approvisionne uniquement PTF3 Bruxelles (flux forcé actuel)
- F2 Marseille approvisionne PTF1, PTF2, PTF4
- PTF2 Amiens dessert C1–C4, C6, C15 (zone Nord/Ouest France)
- PTF4 Barcelone dessert uniquement C9 Madrid + C14 Séville (flux longue distance)

## KPIs réseau baseline

| KPI | Valeur |
|-----|--------|
| Coût total annuel | **€ 1 931 047** |
| km parcourus total | 4 872 357 km (vol. pondérés) |
| dont upstream | 3 248 933 km |
| dont downstream | 1 623 424 km |
| Coût moyen par unité | € 315.94/u |

---

# SLIDE 5 — KPIs de Comparaison

## Grille de KPIs retenue

| KPI | Description | Source |
|-----|-------------|--------|
| **Coût total annuel (€)** | Achat + Transport up + Production + Transport down + Coûts fixes | Objectif LP |
| **Économies vs Baseline** | Δ coût en € et % | Post-solve |
| **km parcourus** | Volume × distance haversine (logistic intensity) | phase1_kpi_enhanced.py |
| **Coût par unité produite** | Coût total / 6 112 unités | Post-solve |
| **Plateformes actives** | Nombre et lesquelles | Décision MIP |
| **Cost-to-serve** | Coût total alloué par (client, produit) | phase1_kpi_enhanced.py |
| **Taux d'utilisation PTF** | Volume / capacité par plateforme | Post-solve |

## Valeurs de référence (S1 Baseline)

- Coût total : **€ 1 931 047**
- km parcourus : **4 872 357 km**
- Coût/unité : **€ 315.94**

---

# SLIDE 6 — Formulation Mathématique

## Variables de décision

$$x_{m,s,i} = \text{unités de matière } m \text{ de fournisseur } s \text{ vers plateforme } i$$
$$z_{p,i,j} = \text{unités de produit } p \text{ de plateforme } i \text{ vers client } j$$
$$y_i \in \{0,1\} = \text{plateforme } i \text{ ouverte (MIP uniquement)}$$

## Fonction objectif (minimisation des coûts)

$$\min \sum_{m,s,i} (c^{achat}_{s,m} + c^{transp}_{s,i}) \cdot x_{m,s,i} + \sum_{p,i,j} (c^{prod}_i + c^{transp}_{i,j}) \cdot z_{p,i,j} + \sum_i f_i \cdot y_i$$

## Contraintes principales

1. **Demande** : $\sum_i z_{p,i,j} = D_{p,j} \quad \forall p, j$
2. **Capacité plateforme** : $\sum_{p,j} z_{p,i,j} \leq Q_i \cdot y_i \quad \forall i$
3. **Capacité fournisseur** : $\sum_i x_{m,s,i} \leq S_{m,s} \quad \forall m, s$
4. **Balance matière** : $\sum_s x_{m,s,i} = \sum_{p,j} \beta_{p,i,m} \cdot z_{p,i,j} \quad \forall m, i$

---

# SLIDE 7 — Phase 2 : Digital Twin (Baseline & Sous-problèmes)

## Modèle de référence — Baseline forcée (S1)

Reproduit les flux actuels via des contraintes de forçage :
- F1 → PTF3 uniquement | F2 → PTF1, PTF2, PTF4
- PTF1 → {C5, C10–C13} | PTF2 → {C1–C4, C6, C15} | PTF3 → {C7, C8} | PTF4 → {C9, C14}

**Coût modélisé = € 1 931 047** ← correspond exactement aux données historiques ✓

## Décomposition en sous-problèmes

| Sous-problème | Décision | Coût partiel |
|---------------|----------|--------------|
| Downstream LP | Routing PTF → Client | €746 794 (dont €120k fixes) |
| Upstream LP | Sourcing Fournisseur → PTF | €701 237 |
| **Séquentiel total** | Down then Up | **€1 448 031** |
| **Global LP (couplé)** | Joint Down + Up | **€1 380 729** |

**Bénéfice du couplage : €67 302 (4.65%)** — la décomposition séquentielle ignore l'impact des choix aval sur les coûts amont.

> Visual: schéma des 3 approches avec flèches de dépendance

---

# SLIDE 8 — Scénario : Baseline Optimisée (S2 Global MIP)

## Configuration

- MIP avec variables binaires $y_i$ (open/close)
- Coûts fixes dans l'objectif
- PTF2 Amiens fermée → **PTF1 Lyon + PTF3 Bruxelles + PTF4 Barcelone**

## Résultat

| Indicateur | S1 Baseline | S2 MIP Optimum | Delta |
|-----------|-------------|----------------|-------|
| Coût total | € 1 931 047 | **€ 1 378 533** | **-28.6%** |
| Économies | — | **€ 552 514** | |
| km parcourus | 4 872 357 | **4 462 478** | **-8.4%** |
| Plateformes | 4 ouvertes | **3 ouvertes** | |

## Flux upstream optimisés

| Route | Baseline | S2 Optimum |
|-------|----------|------------|
| F1 → PTF3 | 671 u | **2 190 u** ↑ |
| F2 → PTF1 | 838 u | 838 u |
| F2 → PTF4 | 1 578 u | 1 578 u |
| F2 → PTF2 | — | 0 (PTF2 fermée) |

> Key insight: F1 Poznan (A=€6, B=€7) est bien moins cher que F2 Marseille (A=€10, B=€12) — il fallait simplement le router correctement.

---

# SLIDE 9 — Scénario : Network Design (S3 — Garder 4 PTF)

## Objectif

Trouver le **routage optimal en gardant les 4 plateformes ouvertes** (zéro CAPEX).

## Configuration

- LP standard, toutes plateformes forcées ouvertes
- Même formulation que S2 mais sans décision open/close

## Résultat

| Indicateur | S1 Baseline | S3 Keep 4 PTF | Delta |
|-----------|-------------|---------------|-------|
| Coût total | € 1 931 047 | **€ 1 380 729** | **-28.5%** |
| Économies | — | **€ 550 318** | |
| CAPEX requis | — | **€ 0** | |
| Plateformes | 4 | 4 | — |

## Insight clé

**99.6% des économies de S2 (€550 318 / €552 514) viennent du re-routage seul.**
La fermeture de PTF2 Amiens ne génère que €2 196/an de gain supplémentaire.

→ Management peut capturer presque toute la valeur **sans fermer de site**.

---

# SLIDE 10 — Scénario : Green Field (S4 — Borne Inférieure)

## Objectif

Quantifier le **potentiel théorique maximum** d'économies en supprimant toutes les contraintes.

## Configuration

- Capacités fournisseurs et plateformes infinies
- Pas de coûts fixes d'ouverture
- LP pur = borne inférieure théorique

## Résultat

| Indicateur | S1 Baseline | S4 Green Field |
|-----------|-------------|----------------|
| Coût total | € 1 931 047 | **€ 1 259 168** |
| Économies | — | **€ 671 879 (34.8%)** |
| Nature | Référence | **Borne inférieure** |

## Interprétation

| Gap | Valeur |
|-----|--------|
| S4 → S2 (coût des contraintes de capacité) | **€ 119 365** |
| S2 → S1 (coût du mauvais routage baseline) | **€ 552 514** |

> Le vrai levier est le routage (€552k), pas les contraintes (€119k).

---

# SLIDE 11 — Scénario : Bruxelles Fermé (S5)

## Objectif

Évaluer l'**impact de fermer PTF3 Bruxelles** — hypothèse stratégique (consolidation régionale, contrainte réglementaire).

## Résultat

| Indicateur | S2 MIP Optimum | S5 Bruxelles Fermé | Delta |
|-----------|----------------|-------------------|-------|
| Coût total | € 1 378 533 | **€ 1 506 257** | **+€127 724** |
| Plateformes | PTF1, PTF3, PTF4 | PTF1, PTF2, PTF4 | |
| C7 Gand, C8 Anvers | servis par PTF3 | reportés sur PTF2 | |

## Pourquoi PTF3 est précieuse

- Plus proche de C7 (Gand) et C8 (Anvers) — transport_down le plus bas
- Nœud naturel pour F1 Poznan (route la plus courte F1→PTF3 : 114.92 €/u)
- PTF3 = hub optimal pour concentrer le volume F1

**Conclusion : fermer Bruxelles coûte €127 724/an vs la configuration optimale. À éviter.**

---

# SLIDE 12 — Scénario : Break Point (S6 — Sensibilité Prix F1)

## Objectif

Jusqu'à quel multiplicateur de prix F1 (Poznan) la topologie reste-t-elle stable ?

## Résultats

| Multiplicateur F1 | Prix A / B | Coût total | Delta vs 1.0x | Plateformes |
|------------------|------------|------------|---------------|-------------|
| × 1.0 (baseline) | €6 / €7 | € 1 378 533 | — | PTF1, PTF3, PTF4 |
| × 1.5 | €9 / €10.5 | € 1 385 787 | +€7 254 | PTF1, PTF3, PTF4 |
| × 2.0 | €12 / €14 | € 1 393 041 | +€14 508 | PTF1, PTF3, PTF4 |
| × 3.0 | €18 / €21 | € 1 407 549 | +€29 016 | PTF1, PTF3, PTF4 |
| × 5.0 | €30 / €35 | € 1 436 534 | +€58 001 | PTF1, PTF3, PTF4 |
| **× 10.0** | €60 / €70 | € 1 507 001 | +€128 468 | **PTF1, PTF2, PTF3, PTF4** |

## Conclusion

**Point de rupture = F1 × 10** — la topologie ne change qu'avec un prix F1 décuplé.
→ La recommandation est **robuste** à toute variation réaliste du prix fournisseur polonais.

> Visual: `outputs/charts/break_point_analysis.png`

---

# SLIDE 13 — Comparaison Synthétique des Scénarios

## Vue d'ensemble

| Scénario | Coût (€) | Économies vs S1 | CAPEX | Plateformes |
|----------|----------|-----------------|-------|-------------|
| S1 Baseline | **1 931 047** | — | — | 4 |
| S3 Keep 4 PTF | **1 380 729** | €550 318 **(28.5%)** | **€0** | 4 |
| **S2 MIP Optimum ★** | **1 378 533** | €552 514 **(28.6%)** | €65 000 | 3 |
| S5 Bruxelles Fermé | 1 506 257 | €424 790 (22.0%) | — | 3 |
| S4 Green Field (LB) | 1 259 168 | €671 879 (34.8%) | — | théorique |

## Décomposition des économies de S2

| Levier | Économie | % |
|--------|----------|---|
| Re-routage upstream (F1 vers PTF3) | **€487 394** | 88.2% |
| Fermeture PTF2 (coût fixe) | €50 000 | 9.1% |
| Réduction achat matières | €14 614 | 2.6% |
| Production + transport downstream | **+€6 274** | −1.1% |
| **TOTAL** | **€552 514** | 100% |

> Visual: `outputs/charts/cost_by_scenario.png` + `outputs/charts/savings_vs_baseline.png`

---

# SLIDE 14 — Scénario Cible & Business Case

## Recommandation : Double Track

### Track A — Quick Win (CAPEX = €0)
Adopter **S3** : re-routage uniquement → **€550 318/an** capturés immédiatement.

### Track B — Full Optimum (CAPEX = €65 000)
Adopter **S2** : Track A + fermeture PTF2 Amiens → €2 196/an supplémentaires.

## Business Case (Track B complet)

| Métrique | Valeur |
|---------|--------|
| Coût annuel actuel (S1) | € 1 931 047 |
| Coût annuel cible (S2) | € 1 378 533 |
| **Économies annuelles** | **€ 552 514 (28.6%)** |
| CAPEX one-time | € 65 000 |
| **Retour sur investissement** | **1.4 mois** |
| VAN 5 ans (taux 8%) | **€ 2 141 189** |

## Roadmap 8 mois

| Phase | Durée | Actions clés |
|-------|-------|--------------|
| Préparation | M1–M2 | Alignement parties prenantes, revue juridique bail PTF2 |
| Pilote | M3–M4 | Run parallèle 20%→60% volume, F1→PTF3 en montée progressive |
| Migration | M5–M6 | 100% sur réseau S2, décommissionnement PTF2 |
| Stabilisation | M7–M8 | Audit coûts réels vs modèle, monitoring F1 (seuil ×5) |

> Visual: `outputs/charts/cost_breakdown.png` + timeline Gantt

---

<!--
  APPENDIX — Supporting material (optional slides)
  =================================================
  Slide A1: Risques & mitigations (tableau complet business_case_summary.txt)
  Slide A2: Cost-to-serve par client/produit (kpi_cost_to_serve.csv → heatmap)
  Slide A3: Utilisation des plateformes (volume_by_platform.png)
  Slide A4: Maps par scénario (maps/scenario_2_global_mip.html, etc.)
  Slide A5: Sensibilité avancée (break point × 5–10, bisection possible)
-->
