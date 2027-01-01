"""Session 11 — compare a decision tree and a random forest on one split.

The original machine_learning/ demos fit iris, print accuracy, and stop.
This script keeps that same split for both models, then reports train
and test scores, a classification report, and a 5-fold check. A second
labeled table (wine) shows why a perfect iris score is not enough.

It also runs the rest of the session 11 practice:
- K-Means with n_init='auto' and random_state
- one GradientBoosting hyperparameter change

Run from the repo root:
    python3 practice/session-11/compare_tree_forest.py
"""

from __future__ import annotations

from sklearn.cluster import KMeans
from sklearn.datasets import load_iris, load_wine, make_blobs
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    adjusted_rand_score,
    classification_report,
    confusion_matrix,
    silhouette_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.tree import DecisionTreeClassifier

# Same split as machine_learning/decision_tree.py and random_forest.py.
TEST_SIZE = 0.2
RANDOM_STATE = 42
N_ESTIMATORS = 100


def make_models() -> tuple[DecisionTreeClassifier, RandomForestClassifier]:
    tree = DecisionTreeClassifier(random_state=RANDOM_STATE)
    forest = RandomForestClassifier(
        n_estimators=N_ESTIMATORS, random_state=RANDOM_STATE
    )
    return tree, forest


def evaluate_classifier(name, model, x_train, x_test, y_train, y_test, target_names):
    model.fit(x_train, y_train)
    train_pred = model.predict(x_train)
    test_pred = model.predict(x_test)
    train_acc = accuracy_score(y_train, train_pred)
    test_acc = accuracy_score(y_test, test_pred)
    print(f"{name}")
    print(f"  train accuracy: {train_acc:.3f}")
    print(f"  test accuracy:  {test_acc:.3f}")
    if hasattr(model, "get_depth"):
        print(f"  tree depth:     {model.get_depth()}")
        print(f"  leaf count:     {model.get_n_leaves()}")
    print("  confusion matrix (rows=true, cols=pred):")
    print(confusion_matrix(y_test, test_pred))
    print(classification_report(y_test, test_pred, target_names=target_names, digits=3))
    return {"train_acc": train_acc, "test_acc": test_acc, "test_pred": test_pred}


def compare_on_split(dataset_name, data, target_names) -> None:
    # Same call as the original demos: no stratify.
    x_train, x_test, y_train, y_test = train_test_split(
        data.data,
        data.target,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
    )
    print(f"=== {dataset_name}: same split for both models ===")
    print(
        f"rows: {len(data.target)}  train: {len(y_train)}  test: {len(y_test)}  "
        f"test_size={TEST_SIZE}  random_state={RANDOM_STATE}"
    )
    tree, forest = make_models()
    tree_scores = evaluate_classifier(
        "decision tree", tree, x_train, x_test, y_train, y_test, target_names
    )
    forest_scores = evaluate_classifier(
        "random forest", forest, x_train, x_test, y_train, y_test, target_names
    )
    print(
        f"{dataset_name} test accuracy  tree={tree_scores['test_acc']:.3f}  "
        f"forest={forest_scores['test_acc']:.3f}"
    )
    print()


def cross_validate(dataset_name, data) -> None:
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    tree, forest = make_models()
    tree_scores = cross_val_score(tree, data.data, data.target, cv=cv)
    forest_scores = cross_val_score(forest, data.data, data.target, cv=cv)
    print(f"=== {dataset_name}: 5-fold stratified accuracy ===")
    print(f"decision tree  folds={tree_scores.round(3)}  mean={tree_scores.mean():.3f}")
    print(
        f"random forest  folds={forest_scores.round(3)}  mean={forest_scores.mean():.3f}"
    )
    print()


def kmeans_practice() -> None:
    # Same toy blobs as machine_learning/k_means_algorithm.py, with a seed.
    x, true_labels = make_blobs(n_samples=300, centers=4, random_state=RANDOM_STATE)
    kmeans = KMeans(n_clusters=4, n_init="auto", random_state=RANDOM_STATE)
    labels = kmeans.fit_predict(x)
    print("=== K-Means on unlabeled blobs ===")
    print("n_clusters=4  n_init='auto'  random_state=42")
    print(f"inertia:          {kmeans.inertia_:.3f}")
    print(f"silhouette:       {silhouette_score(x, labels):.3f}")
    print(f"adjusted Rand:    {adjusted_rand_score(true_labels, labels):.3f}")
    print("trusted metric for unlabeled points: silhouette (and a plot of the clusters)")
    print()


def boosting_practice() -> None:
    wine = load_wine()
    x_train, x_test, y_train, y_test = train_test_split(
        wine.data,
        wine.target,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
    )
    default = GradientBoostingClassifier(random_state=RANDOM_STATE)
    changed = GradientBoostingClassifier(max_depth=1, random_state=RANDOM_STATE)
    default.fit(x_train, y_train)
    changed.fit(x_train, y_train)
    default_acc = accuracy_score(y_test, default.predict(x_test))
    changed_acc = accuracy_score(y_test, changed.predict(x_test))
    print("=== Gradient boosting: change one hyperparameter ===")
    print("dataset: wine, same split as the tree/forest comparison")
    print(f"default max_depth=3  test accuracy: {default_acc:.3f}")
    print(f"changed max_depth=1  test accuracy: {changed_acc:.3f}")
    print("iris would hide this: both settings usually score 1.0 there")
    print()


def explain_iris_limit() -> None:
    print("=== When iris accuracy is not enough ===")
    print(
        "Iris has 150 rows and three well-separated classes. The usual "
        "80/20 split leaves 30 test flowers. A single unconstrained tree "
        "and a 100-tree forest can both score 1.000 on that split."
    )
    print(
        "That number is not enough when:"
    )
    print("  1. Both models look perfect, so accuracy cannot pick a winner.")
    print("  2. The tree already memorized the training rows (train accuracy 1.0).")
    print("  3. One lucky split hid fold-to-fold variation; 5-fold scores dip below 1.")
    print("  4. You need per-class errors, not one overall fraction.")
    print("  5. The next table is harder. Wine and similar labeled tables separate")
    print("     a single tree from a forest even when iris did not.")
    print(
        "For a labeled table, trust a held-out classification report "
        "(precision, recall, F1) plus cross-validation. For unlabeled "
        "points, trust silhouette or a cluster plot, not accuracy."
    )


def main() -> None:
    iris = load_iris()
    wine = load_wine()

    # Match the original demos: iris, test_size=0.2, random_state=42.
    compare_on_split("iris", iris, iris.target_names)
    cross_validate("iris", iris)

    compare_on_split("wine", wine, wine.target_names)
    cross_validate("wine", wine)

    kmeans_practice()
    boosting_practice()
    explain_iris_limit()


if __name__ == "__main__":
    main()
