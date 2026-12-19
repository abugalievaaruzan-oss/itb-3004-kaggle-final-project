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

State the important data issues, how you handled them, split strategy and sizes, and how you guarded against leakage.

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

Report held-out performance and the evaluation setup. Link to the supporting chart or error analysis and explain at least one failure case or limitation. For B or A level, report the error comparison and sample sizes for at least two meaningful groups or ranges. Add a Kaggle result link if applicable.

## Reproduction steps

1. `python3 -m venv .venv && source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. Put Kaggle API key in `~/.kaggle/kaggle.json`
4. `python src/download_data.py`
5. Run notebooks in `notebooks/` in numeric order. Random seed: 42 everywhere.

## Sources and assistance

Credit Kaggle notebooks, libraries, external code, and other assistance. Explain which parts you implemented or adapted.

## Defence materials

Link your deck or demo outline within the repository.

## Related machine learning paper (A level)

Give the citation and link, the research question, the main method, and a key result or limitation. Describe the idea you implemented or adapted and your hypothesis. Link to the code and show results with and without the idea, including the robustness check. Explain what your results say about the paper's findings in your setting. For B or D level, mark this section `N/A`.
