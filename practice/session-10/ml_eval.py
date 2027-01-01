"""Session 10 — machine learning with real metrics.

The original scripts in machine_learning/ fit a model and, for
classification, print accuracy. This practice keeps the same datasets
and train/test split, then reports regression error, a classification
report, and what each classifier got wrong. KNN and SVM run inside a
Pipeline so StandardScaler sees only the training fold.

Run from the repo root:
    python3 practice/session-10/ml_eval.py
"""

from __future__ import annotations

import numpy as np
from sklearn.datasets import load_iris
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    mean_absolute_error,
    r2_score,
)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

# Match the original demos so the scores are comparable.
TEST_SIZE = 0.2
RANDOM_STATE = 42


def report_regression() -> None:
    """Fit the toy line from linear_regression.py and print test error."""
    # Same six points as machine_learning/linear_regression.py.
    x = np.array([[1], [2], [3], [4], [5], [6]], dtype=float)
    y = np.array([2.0, 4.0, 5.0, 6.0, 9.0, 11.0])

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=TEST_SIZE, random_state=RANDOM_STATE
    )
    model = LinearRegression()
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)

    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)

    print("=== Linear regression (toy series) ===")
    print(f"train rows: {len(y_train)}  test rows: {len(y_test)}")
    print(f"MAE: {mae:.4f}")
    print(f"R^2: {r2:.4f}")
    print("test x, actual y, predicted y, absolute error:")
    for feature, actual, predicted in zip(x_test.ravel(), y_test, predictions):
        error = abs(actual - predicted)
        print(f"  x={feature:.0f}  actual={actual:.1f}  predicted={predicted:.3f}  |err|={error:.3f}")
    # Two test points cannot support a stable R^2. A negative score means
    # the fit is worse than predicting the test-set mean.
    if r2 < 0:
        print("note: R^2 is negative on this tiny test split")
    print()


def _print_mistakes(y_true, y_pred, target_names) -> None:
    """Print each test row the classifier labeled incorrectly."""
    wrong = np.flatnonzero(y_true != y_pred)
    if len(wrong) == 0:
        print("mistakes: none on this test split")
        return
    print(f"mistakes: {len(wrong)} of {len(y_true)} test rows")
    for index in wrong:
        actual = target_names[y_true[index]]
        guessed = target_names[y_pred[index]]
        print(f"  test row {index}: actual={actual}  predicted={guessed}")


def _evaluate_classifier(name, model, x_train, x_test, y_train, y_test, target_names) -> None:
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    accuracy = accuracy_score(y_test, predictions)
    print(f"=== {name} ===")
    print(f"accuracy: {accuracy:.4f} ({accuracy * 100:.2f}%)")
    print(classification_report(y_test, predictions, target_names=target_names, digits=4))
    _print_mistakes(y_test, predictions, target_names)
    print()


def report_classification() -> None:
    """Fit logistic regression, scaled KNN, and scaled SVM on iris."""
    data = load_iris()
    x_train, x_test, y_train, y_test = train_test_split(
        data.data,
        data.target,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=data.target,
    )
    names = data.target_names

    print("=== Iris split ===")
    print(f"train rows: {len(y_train)}  test rows: {len(y_test)}")
    print("Iris is small and nearly linearly separable, so a high accuracy")
    print("does not prove the model would hold up on a harder table.")
    print()

    # Default max_iter=100 can stop before the solver converges.
    logistic = LogisticRegression(max_iter=1000)
    _evaluate_classifier(
        "Logistic regression",
        logistic,
        x_train,
        x_test,
        y_train,
        y_test,
        names,
    )

    # Distance-based models need features on a common scale. The scaler
    # is fit on the training fold only, inside the Pipeline.
    knn = Pipeline(
        [
            ("scale", StandardScaler()),
            ("model", KNeighborsClassifier(n_neighbors=3)),
        ]
    )
    _evaluate_classifier(
        "KNN (k=3) with StandardScaler",
        knn,
        x_train,
        x_test,
        y_train,
        y_test,
        names,
    )

    svm = Pipeline(
        [
            ("scale", StandardScaler()),
            ("model", SVC(kernel="rbf")),
        ]
    )
    _evaluate_classifier(
        "SVM (RBF) with StandardScaler",
        svm,
        x_train,
        x_test,
        y_train,
        y_test,
        names,
    )


def main() -> None:
    report_regression()
    report_classification()


if __name__ == "__main__":
    main()
