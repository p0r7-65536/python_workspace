"""Sessions 10–11 — train/test metrics, scaling, and a pipeline.

The machine_learning/ scripts often print accuracy on iris and stop.
This lesson reports regression error, a classification report, and a
scaled KNN pipeline. Plots are saved; nothing calls plt.show().

Run:
    python3 lessons/09_ml_eval.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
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

OUTPUT_DIR = Path(__file__).resolve().parent / "output"


def regression_demo() -> None:
    # Same tiny series as machine_learning/linear_regression.py, plus metrics.
    x = np.array([[1], [2], [3], [4], [5], [6]], dtype=float)
    y = np.array([2, 4, 5, 6, 9, 11], dtype=float)
    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.33, random_state=42
    )
    model = LinearRegression()
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    print("linear regression MAE:", round(mean_absolute_error(y_test, predictions), 3))
    r2 = r2_score(y_test, predictions)
    print("linear regression R^2:", round(r2, 3))
    # Six points and a two-row test set can produce a negative R^2.
    # That is a useful warning: a tiny split is not a trustworthy score.
    if r2 < 0:
        print("note: R^2 is negative because this toy test split is tiny")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots()
    ax.scatter(x, y, label="actual")
    ax.plot(x, model.predict(x), label="fit")
    ax.legend()
    ax.set_title("Linear regression")
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "linear_regression.png")
    plt.close(fig)


def classification_demo() -> None:
    data = load_iris()
    x_train, x_test, y_train, y_test = train_test_split(
        data.data, data.target, test_size=0.2, random_state=42, stratify=data.target
    )

    logistic = LogisticRegression(max_iter=200)
    logistic.fit(x_train, y_train)
    logistic_pred = logistic.predict(x_test)
    print("logistic accuracy:", round(accuracy_score(y_test, logistic_pred), 3))
    print(classification_report(y_test, logistic_pred, target_names=data.target_names))

    knn = Pipeline(
        [
            ("scale", StandardScaler()),
            ("model", KNeighborsClassifier(n_neighbors=3)),
        ]
    )
    knn.fit(x_train, y_train)
    knn_pred = knn.predict(x_test)
    print("scaled KNN accuracy:", round(accuracy_score(y_test, knn_pred), 3))


def main() -> None:
    regression_demo()
    classification_demo()
    print("plots written under", OUTPUT_DIR)


if __name__ == "__main__":
    main()
