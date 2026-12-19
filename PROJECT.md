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

Link your deck or demo outline within the repository.

## Related machine learning paper (A level)

Give the citation and link, the research question, the main method, and a key result or limitation. Describe the idea you implemented or adapted and your hypothesis. Link to the code and show results with and without the idea, including the robustness check. Explain what your results say about the paper's findings in your setting. For B or D level, mark this section `N/A`.
