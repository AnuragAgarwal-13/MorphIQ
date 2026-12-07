import json
from pathlib import Path

import joblib
import pandas as pd

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB

from sklearn.model_selection import (
    StratifiedGroupKFold,
    cross_val_score
)

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
    f1_score
)


BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = BASE_DIR / "data" / "intents.csv"

ARTIFACTS_DIR = BASE_DIR / "artifacts"


def load_dataset():

    df = pd.read_csv(DATA_FILE)

    required_columns = {
        "text",
        "intent",
        "group_id"
    }

    if not required_columns.issubset(df.columns):
        raise ValueError("Invalid dataset columns")

    df = df.dropna(
        subset=["text", "intent", "group_id"]
    )

    df["text"] = df["text"].str.strip().str.lower()

    df = df[df["text"] != ""]

    df = df.drop_duplicates(
        subset=["text", "intent"]
    ).reset_index(drop=True)

    return df


def build_pipeline(classifier):

    return Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                sublinear_tf=True
            )
        ),
        (
            "classifier",
            classifier
        )
    ])


def train_models():

    ARTIFACTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df = load_dataset()

    X = df["text"]
    y = df["intent"]
    groups = df["group_id"]

    print("Dataset loaded successfully")
    print(f"Unique examples: {len(df)}")
    print(f"Intent classes: {y.nunique()}")
    print("\nClass distribution:")
    print(y.value_counts())

    # Group-aware held-out test split

    splitter = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    train_idx, test_idx = next(
        splitter.split(X, y, groups)
    )

    X_train = X.iloc[train_idx]
    X_test = X.iloc[test_idx]

    y_train = y.iloc[train_idx]
    y_test = y.iloc[test_idx]

    groups_train = groups.iloc[train_idx]
    groups_test = groups.iloc[test_idx]

    assert set(groups_train).isdisjoint(
        set(groups_test)
    )

    print("\nTraining examples:", len(X_train))
    print("Testing examples:", len(X_test))

    print("Group leakage check: PASSED")

    models = {
        "Logistic Regression": build_pipeline(
            LogisticRegression(
                max_iter=1000,
                random_state=42,
                C=5.0
            )
        ),

        "Multinomial Naive Bayes": build_pipeline(
            MultinomialNB(alpha=0.5)
        )
    }

    validation = StratifiedGroupKFold(
        n_splits=4,
        shuffle=True,
        random_state=42
    )

    results = {}

    best_model = None
    best_model_name = None
    best_score = -1

    for name, pipeline in models.items():

        print(f"\nEvaluating: {name}")

        scores = cross_val_score(
            pipeline,
            X_train,
            y_train,
            groups=groups_train,
            cv=validation,
            scoring="f1_macro",
            error_score="raise"
        )

        mean_score = float(scores.mean())

        results[name] = {
            "cv_macro_f1": mean_score,
            "cv_std": float(scores.std())
        }

        print(f"Cross-validation F1: {mean_score:.4f}")

        if mean_score > best_score:

            best_score = mean_score
            best_model = pipeline
            best_model_name = name

    # Train selected model

    best_model.fit(X_train, y_train)

    # Evaluate on held-out test data

    predictions = best_model.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    macro_f1 = f1_score(
        y_test,
        predictions,
        average="macro"
    )

    report = classification_report(
        y_test,
        predictions,
        zero_division=0
    )

    print("\n" + "=" * 50)
    print("FINAL MODEL EVALUATION")
    print("=" * 50)

    print(f"Selected model: {best_model_name}")
    print(f"Test accuracy: {accuracy:.4f}")
    print(f"Test macro F1: {macro_f1:.4f}")

    print("\nClassification Report:")
    print(report)

    # Confusion matrix

    labels = sorted(y.unique())

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=labels
    )

    display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=labels
    )

    fig, ax = plt.subplots(
        figsize=(12, 10)
    )

    display.plot(
        ax=ax,
        cmap="Blues",
        xticks_rotation=45
    )

    plt.title("MorphIQ Intent Classification")

    plt.tight_layout()

    plt.savefig(
        ARTIFACTS_DIR / "confusion_matrix.png",
        dpi=150
    )

    plt.close(fig)

    # Save trained model

    joblib.dump(
        best_model,
        ARTIFACTS_DIR / "intent_model.joblib"
    )

    metrics = {
        "selected_model": best_model_name,
        "dataset_size": len(df),
        "training_size": len(X_train),
        "test_size": len(X_test),
        "test_accuracy": float(accuracy),
        "test_macro_f1": float(macro_f1),
        "model_comparison": results,
        "classification_report": classification_report(
            y_test,
            predictions,
            output_dict=True,
            zero_division=0
        )
    }

    with open(
        ARTIFACTS_DIR / "metrics.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metrics,
            file,
            indent=4
        )

    print("\nModel training completed successfully!")
    print("Model and evaluation artifacts saved.")


if __name__ == "__main__":

    train_models()