# Project report

## Submission details

- Project title: Classifying stars, galaxies and quasars from SDSS photometry
- Target level (A, B, or D): A
- Kaggle competition or dataset URL: https://www.kaggle.com/datasets/fedesoriano/stellar-classification-dataset-sdss17
- Repository URL: https://github.com/abugalievaaruzan-oss/itb-3004-kaggle-final-project

Follow the submission steps in [README.md](README.md).

## Prediction task and data

Describe the question, intended use, target, unit of observation, source terms, and how the instructor can obtain the data.

## Data preparation and split

- Missing values: none.
- Outliers: 1 row had placeholder value -9999 in the `u`, `g`, `z` magnitudes (failed measurement) and was removed.
- Dropped columns: `obj_ID`, `run_ID`, `rerun_ID`, `cam_col`, `field_ID`, `spec_obj_ID`, `plate`, `MJD`, `fiber_ID`. They describe how/when the object was observed, not what it is; keeping them could let the model learn survey artefacts (leakage risk).
- Features used (8): `alpha`, `delta`, `u`, `g`, `r`, `i`, `z`, `redshift`.
- Split: stratified random 80/20 train/test (79,999 / 20,000 rows), `random_state=42`. Objects are independent observations with no time order or groups, so a random stratified split is appropriate. Class proportions are preserved in both parts.
- Leakage guards: the test set was set aside before any modelling and used once, for the final model only. Scaling is fitted inside each CV training fold via a Pipeline.

## Metric, baseline, and experiments

- Metric: macro-averaged F1 (higher is better). Classes are imbalanced (~59% galaxies), so accuracy would look high even for a model that ignores quasars and stars. Macro-F1 weights all three classes equally.
- Validation: stratified 5-fold CV on the training set (80%); the same folds are used for every model. Scaling is fitted inside each training fold via a Pipeline.
- Baseline: majority class (always GALAXY): macro-F1 = 0.2486 ± 0.0000.
- Model families (mean ± std over 5 folds):
  - Logistic Regression (linear): 0.9488 ± 0.0028
  - Histogram Gradient Boosting (tree ensemble): 0.9710 ± 0.0020
- Fold-to-fold variation is small (std ≤ 0.003), so the ranking of models is stable.
- Per-fold scores: `results/cv_scores.csv`.

## Final result and limitations

- Final model: HistGradientBoostingClassifier, `max_leaf_nodes=127`, chosen because it had the best mean CV macro-F1 in the complexity comparison (7: 0.9692 ± 0.0018, 31: 0.9710 ± 0.0018, 127: 0.9719 ± 0.0011).
- Held-out test result: macro-F1 = **0.9733**, accuracy = 0.9768 (20,000 objects). The test score is in line with CV (0.9719), so there is no sign of overfitting to the validation folds.
- Per class (test): GALAXY F1 0.981, STAR F1 0.991, QSO F1 0.948 (recall 0.934) — quasars are the hardest class.
- Confusion matrix: `results/confusion_matrix.png`.

Error comparison by redshift range (test set, `results/errors_by_redshift.csv`):

| Redshift | n | Error rate | Main class |
|---|---|---|---|
| < 0.1 | 6046 | 1.5% | STAR |
| 0.1–0.5 | 5312 | 2.1% | GALAXY |
| 0.5–1 | 5421 | 3.1% | GALAXY |
| 1–2 | 1953 | 4.7% | QSO |
| > 2 | 1268 | 0.0% | QSO |

Errors increase with redshift and peak in the 1–2 range, where distant galaxies and nearby quasars have overlapping redshifts and similar colours. Above redshift 2 only quasars occur, so the model makes no errors there.

Failure case: the most common error is QSO predicted as GALAXY (248 of 463 test errors). Example: object 31944 is a quasar with redshift 0.07 — a value typical for galaxies — and galaxy-like magnitudes, so the model labels it GALAXY. Such low-redshift quasars are rare in training data and look like their host galaxies.

Limitation: `redshift` is by far the most informative feature, but it is measured from spectra. In a real pipeline that pre-sorts objects *before* spectroscopy, it would not be available, so these scores are optimistic for that use case.

## Reproduction steps

1. `python3 -m venv .venv && source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. Put Kaggle API key in `~/.kaggle/kaggle.json`
4. `python src/download_data.py`
5. Run notebooks in `notebooks/` in numeric order. Random seed: 42 everywhere.

## Sources and assistance

- Dataset: fedesoriano, "Stellar Classification Dataset - SDSS17", Kaggle; data from the Sloan Digital Sky Survey DR17.
- Libraries: pandas, NumPy, scikit-learn, imbalanced-learn, matplotlib, seaborn, kagglehub.
- Assistance: Claude (Anthropic) helped choose the topic, plan the steps and draft code cells and documentation text; I ran all code, checked the outputs and made the modelling decisions.
- No Kaggle notebooks were copied.

## Defence materials

Defence outline: [DEFENCE.md](DEFENCE.md). Live demo: re-run `notebooks/02_models.ipynb` to reproduce the test macro-F1 of 0.9733.

## Related machine learning paper (A level)
Paper: Chawla, N. V., Bowyer, K. W., Hall, L. O., & Kegelmeyer, W. P. (2002). SMOTE: Synthetic Minority Over-sampling Technique. Journal of Artificial Intelligence Research, 16, 321–357. https://doi.org/10.1613/jair.953

- Research question: how can a classifier be made to recognise a rare (minority) class better when training data are imbalanced?
- Method: instead of duplicating minority examples, SMOTE creates synthetic ones by interpolating between a minority example and one of its k nearest minority-class neighbours. This makes the decision region for the minority class larger and more general.
- Key finding: across several imbalanced datasets and classifiers, SMOTE (especially combined with under-sampling of the majority class) improved detection of the minority class compared with plain over- or under-sampling.
- Limitation: synthetic points can fall into regions where classes overlap, so gains in minority recall may come with more false positives.

Idea implemented: SMOTE inside an `imblearn` Pipeline (StandardScaler → SMOTE → HGB, `max_leaf_nodes=127`), so synthetic samples are generated only from the training part of each fold. Code: `notebooks/03_smote.ipynb`.

Hypothesis: SMOTE will raise recall for quasars (the hardest minority class) but give little or no gain in overall macro-F1, because the imbalance here is moderate (~19% QSO) and gradient boosting already handles it well.

Controlled comparison (same 5 stratified folds, same model and settings; only SMOTE on/off), `results/smote_comparison.csv`:

| Condition | SMOTE | Macro-F1 (mean ± std) | QSO recall |
|---|---|---|---|
| All features | no | 0.9719 ± 0.0011 | 0.9293 |
| All features | yes | 0.9702 ± 0.0013 | 0.9427 |
| No redshift | no | 0.8436 ± 0.0027 | 0.8001 |
| No redshift | yes | 0.8400 ± 0.0025 | 0.8279 |

Robustness check: repeated the comparison without `redshift`. Justification: redshift comes from spectroscopy and would be unavailable when pre-sorting objects before follow-up; without it the classes overlap much more, which is the situation SMOTE is designed for.

What the results say about the paper:
- Agrees: SMOTE consistently improved minority-class detection (QSO recall +1.3 pp with all features, +2.8 pp without redshift). The gain was about twice as large in the harder, more overlapping setting.
- Differs: overall macro-F1 did not improve (−0.0017 and −0.0036, about one fold-std, so roughly no change). Extra quasar predictions also produced more false positives among galaxies, matching the paper's noted limitation about class overlap.
- Conclusion: in this dataset SMOTE is useful only if missing a quasar is more costly than a false alarm; for balanced overall performance the model without SMOTE remains the final choice.
