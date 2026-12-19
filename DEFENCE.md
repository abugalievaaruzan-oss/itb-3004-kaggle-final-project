# Defence: Classifying stars, galaxies and quasars (SDSS17)

## 1. Task
- Predict `class` (GALAXY / STAR / QSO) of a sky object from SDSS photometry + redshift.
- Users: astronomers pre-sorting large survey catalogues.
- Data: Kaggle "Stellar Classification Dataset - SDSS17", 100,000 objects.

## 2. Data and leakage
- 1 row with -9999 magnitudes (failed measurement) removed.
- 9 ID / observation columns dropped (obj_ID, plate, MJD, fiber_ID, ...): they describe *how* the object was observed, not *what* it is.
- Classes imbalanced: ~59% GALAXY, ~22% STAR, ~19% QSO (`class_distribution.png`).

## 3. Split and metric
- Stratified 80/20 train/test, seed 42. Test set used once, at the end.
- Stratified 5-fold CV on train; same folds for every model; scaling inside a Pipeline.
- Metric: macro-F1 — accuracy would hide poor quasar detection.

## 4. Baseline vs models (CV macro-F1, mean ± std)
| Model | Macro-F1 |
|---|---|
| Majority class (baseline) | 0.2486 ± 0.0000 |
| Logistic Regression | 0.9488 ± 0.0028 |
| Gradient Boosting (HGB) | 0.9710 ± 0.0020 |

Tree complexity (max_leaf_nodes): 7 → 0.9692, 31 → 0.9710, **127 → 0.9719** (chosen on CV).

## 5. Final result (held-out test)
- **Macro-F1 = 0.9733**, accuracy 0.9768 — consistent with CV (0.9719).
- QSO is hardest (recall 0.934); STAR almost perfect (F1 0.991).
- Confusion matrix: `results/confusion_matrix.png`.

## 6. Errors by group (redshift)
- Error rate rises from 1.5% (z < 0.1) to 4.7% (z 1–2), 0% above z = 2.
- Most common error: QSO → GALAXY (248 of 463). Low-redshift quasars look like galaxies.

## 7. Paper: SMOTE (Chawla et al., 2002)
- Idea: create synthetic minority examples by interpolating between neighbours.
- With vs without SMOTE (same folds): QSO recall +1.3 pp, macro-F1 −0.0017.
- Robustness (no redshift): QSO recall +2.8 pp, macro-F1 −0.0036.
- Agrees with paper: better minority recall, larger gain when classes overlap. Differs: no overall gain.

## 8. Limitation and trade-off
- Redshift comes from spectroscopy; without it macro-F1 drops 0.97 → 0.84.
- Trade-off decision: deeper trees (127 leaves) gave the best CV score with lowest variance; cost is a slower, less interpretable model.

## Live demo
1. `source .venv/bin/activate && jupyter notebook`
2. Open `notebooks/02_models.ipynb` → Kernel → Restart & Run All.
3. Show test macro-F1 = 0.9733 and the confusion matrix.
