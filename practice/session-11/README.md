# Session 11 — trees, clustering, and boosting

Read the original scripts under `machine_learning/`. Do not edit them.
This folder only holds the session 11 practice.

## Run

From the repo root, after installing scikit-learn:

```bash
python3 practice/session-11/compare_tree_forest.py
```

The script compares a decision tree and a random forest on the same
split (`test_size=0.2`, `random_state=42`), then repeats the comparison
on wine. It also runs K-Means with `n_init='auto'` and changes one
boosting hyperparameter (`max_depth`).

## When iris accuracy is not enough

Iris is small and easy. The usual split has 30 test rows. A single tree
and a random forest can both print accuracy `1.0`, which is what the
original demos often show. That score cannot choose between the models,
does not show overfitting, and does not say which class failed.

Trust a held-out classification report and cross-validation on a labeled
table. For unlabeled points, use K-Means or DBSCAN and trust silhouette
or a cluster plot. PCA is for visualization, not a classifier.

XGBoost, LightGBM, and CatBoost on iris mostly teach the import. Change
a hyperparameter on a harder table if you want a metric that can move.
