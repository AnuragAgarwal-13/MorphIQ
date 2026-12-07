import json

import joblib
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from sklearn.pipeline import Pipeline, FeatureUnion

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from sklearn.model_selection import (
    StratifiedGroupKFold,
    GridSearchCV
)

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    ConfusionMatrixDisplay
)

from scripts.train_model import load_dataset, ARTIFACTS_DIR


V2_DIR = ARTIFACTS_DIR / "v2"


def train_model_v2():

    V2_DIR.mkdir(parents=True, exist_ok=True)

    df = load_dataset()

    X = df["text"]
    y = df["intent"]
    groups = df["group_id"]

    # Preserve the original baseline split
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

    print("Group leakage check: PASSED")

    # Hybrid feature extraction

    features = FeatureUnion([

        (
            "word_tfidf",
            TfidfVectorizer(
                analyzer="word",
                ngram_range=(1, 2),
                lowercase=True,
                sublinear_tf=True
            )
        ),

        (
            "char_tfidf",
            TfidfVectorizer(
                analyzer="char_wb",
                ngram_range=(3, 5),
                lowercase=True,
                sublinear_tf=True
            )
        )

    ])

    pipeline = Pipeline([

        ("features", features),

        (
            "classifier",
            LogisticRegression(
                max_iter=2000,
                random_state=42
            )
        )

    ])

    # Hyperparameter tuning

    param_grid = {

        "classifier__C": [
            0.5, 1.0, 5.0, 10.0
        ],

        "classifier__class_weight": [
            None, "balanced"
        ],

        "features__transformer_weights": [
            {
                "word_tfidf": 1.0,
                "char_tfidf": 1.0
            },
            {
                "word_tfidf": 1.0,
                "char_tfidf": 0.5
            },
            {
                "word_tfidf": 0.5,
                "char_tfidf": 1.0
            }
        ]

    }

    validation = StratifiedGroupKFold(
        n_splits=4,
        shuffle=True,
        random_state=42
    )

    search = GridSearchCV(

        estimator=pipeline,

        param_grid=param_grid,

        cv=validation,

        scoring="f1_macro",

        n_jobs=1,

        verbose=1,

        error_score="raise"

    )

    print("\nStarting Model V2 training...")

    search.fit(
        X_train,
        y_train,
        groups=groups_train
    )

    model = search.best_estimator_

    predictions = model.predict(X_test)

    labels = sorted(y.unique())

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
        labels=labels,
        output_dict=True,
        zero_division=0
    )

    print("\n" + "=" * 50)
    print("MORPHIQ MODEL V2 EVALUATION")
    print("=" * 50)

    print("Best parameters:")
    print(search.best_params_)

    print(
        f"\nCross-validation F1: "
        f"{search.best_score_:.4f}"
    )

    print(f"Test accuracy: {accuracy:.4f}")
    print(f"Test macro F1: {macro_f1:.4f}")

    print("\nClassification report:")

    print(
        classification_report(
            y_test,
            predictions,
            labels=labels,
            zero_division=0
        )
    )

    # Save confusion matrix

    fig, ax = plt.subplots(figsize=(12, 10))

    ConfusionMatrixDisplay.from_predictions(
        y_test,
        predictions,
        labels=labels,
        cmap="Blues",
        xticks_rotation=45,
        ax=ax
    )

    plt.title("MorphIQ Model V2")

    plt.tight_layout()

    plt.savefig(
        V2_DIR / "confusion_matrix.png",
        dpi=150
    )

    plt.close(fig)

    # Save trained model

    joblib.dump(
        model,
        V2_DIR / "intent_model.joblib"
    )

    metrics = {

        "model_version": "v2",

        "selected_model":
            "Hybrid TF-IDF Logistic Regression",

        "best_parameters": search.best_params_,

        "cv_macro_f1": float(search.best_score_),

        "test_accuracy": float(accuracy),

        "test_macro_f1": float(macro_f1),

        "classification_report": report

    }

    with open(
        V2_DIR / "metrics.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(metrics, file, indent=4)

    print("\nModel V2 training completed!")
    print("Artifacts saved successfully.")


if __name__ == "__main__":
    train_model_v2()