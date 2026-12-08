"""Machine learning training, cross-validation, evaluation, and artifact export."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEANED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "employee_attrition_cleaned.csv"
MODELS_DIR = PROJECT_ROOT / "models"
FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"

RANDOM_STATE = 42

NUMERIC_FEATURES = [
    "Age",
    "DailyRate",
    "DistanceFromHome",
    "Education",
    "EnvironmentSatisfaction",
    "HourlyRate",
    "JobInvolvement",
    "JobLevel",
    "JobSatisfaction",
    "MonthlyIncome",
    "MonthlyRate",
    "NumCompaniesWorked",
    "PercentSalaryHike",
    "PerformanceRating",
    "RelationshipSatisfaction",
    "StockOptionLevel",
    "TotalWorkingYears",
    "TrainingTimesLastYear",
    "WorkLifeBalance",
    "YearsAtCompany",
    "YearsInCurrentRole",
    "YearsSinceLastPromotion",
    "YearsWithCurrManager",
]

CATEGORICAL_FEATURES = [
    "BusinessTravel",
    "Department",
    "EducationField",
    "Gender",
    "JobRole",
    "MaritalStatus",
    "OverTime",
]

FEATURE_COLUMNS = NUMERIC_FEATURES + CATEGORICAL_FEATURES
TARGET_COLUMN = "AttritionFlag"


def build_preprocessor() -> ColumnTransformer:
    """Create leakage-safe ColumnTransformer for numeric scaling and one-hot encoding."""
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                CATEGORICAL_FEATURES,
            ),
        ],
        remainder="drop",
    )


def build_candidate_models(random_state: int = RANDOM_STATE) -> dict[str, Any]:
    """Instantiate candidate classifiers configured for imbalanced attrition data."""
    return {
        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            C=0.5,
            random_state=random_state,
        ),
        "Decision Tree": DecisionTreeClassifier(
            max_depth=5,
            min_samples_leaf=15,
            class_weight="balanced",
            random_state=random_state,
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=300,
            max_depth=8,
            min_samples_leaf=5,
            class_weight="balanced_subsample",
            random_state=random_state,
            n_jobs=-1,
        ),
    }


def _extract_feature_importance(pipeline: Pipeline, model_name: str) -> pd.DataFrame:
    """Extract interpretable feature importance / coefficient magnitude from a fitted pipeline."""
    preprocessor = pipeline.named_steps["preprocessor"]
    clf = pipeline.named_steps["classifier"]
    feature_names = preprocessor.get_feature_names_out()
    clean_names = [name.split("__", 1)[-1] for name in feature_names]

    if hasattr(clf, "feature_importances_"):
        scores = clf.feature_importances_
        df_imp = pd.DataFrame(
            {"feature": clean_names, "importance": scores, "direction": "non_directional"}
        )
    elif hasattr(clf, "coef_"):
        coefs = clf.coef_[0]
        df_imp = pd.DataFrame(
            {
                "feature": clean_names,
                "importance": np.abs(coefs),
                "coefficient": coefs,
                "direction": np.where(coefs >= 0, "increases_attrition", "decreases_attrition"),
            }
        )
    else:
        return pd.DataFrame(columns=["feature", "importance"])

    return df_imp.sort_values("importance", ascending=False).reset_index(drop=True)


def _save_evaluation_figures(
    results_detail: dict[str, dict[str, Any]],
    y_test: pd.Series,
    best_model_name: str,
    best_importance: pd.DataFrame,
    figures_dir: Path = FIGURES_DIR,
) -> list[str]:
    """Generate ROC curves, confusion matrices, and top feature importance plots."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []

    # 1. ROC Curves comparison
    fig, ax = plt.subplots(figsize=(8, 5.5))
    for name, info in results_detail.items():
        fpr, tpr, _ = roc_curve(y_test, info["y_proba"])
        ax.plot(fpr, tpr, linewidth=2, label=f"{name} (AUC = {info['roc_auc']:.3f})")
    ax.plot([0, 1], [0, 1], "k--", linewidth=1, label="Random Baseline (AUC = 0.500)")
    ax.set_title("ROC Curve Comparison (Held-Out Test Set)", fontsize=13, fontweight="bold")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate (Recall)")
    ax.legend(loc="lower right")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    roc_path = figures_dir / "15_ml_roc_curves.png"
    fig.savefig(roc_path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    saved.append(str(roc_path.relative_to(PROJECT_ROOT)))

    # 2. Confusion Matrices side-by-side
    fig, axes = plt.subplots(1, len(results_detail), figsize=(14, 4.2))
    for ax, (name, info) in zip(axes, results_detail.items()):
        cm = np.array(info["confusion_matrix"])
        sns.heatmap(
            cm,
            annot=True,
            fmt="d",
            cmap="Blues",
            cbar=False,
            xticklabels=["Pred Stay", "Pred Leave"],
            yticklabels=["Actual Stay", "Actual Leave"],
            ax=ax,
        )
        ax.set_title(f"{name}\nF1={info['f1_score']:.3f} | Recall={info['recall']:.3f}", fontweight="bold")
    fig.suptitle("Confusion Matrices Across Candidate Models (Test N = 294)", fontsize=13, fontweight="bold", y=1.03)
    cm_path = figures_dir / "16_ml_confusion_matrices.png"
    fig.savefig(cm_path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    saved.append(str(cm_path.relative_to(PROJECT_ROOT)))

    # 3. Top 15 Feature Importances for the best model
    top15 = best_importance.head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9.5, 6))
    if "direction" in top15.columns and set(top15["direction"]) != {"non_directional"}:
        from matplotlib.patches import Patch

        colors = ["#E74C3C" if d == "increases_attrition" else "#2E86AB" for d in top15["direction"]]
        ax.barh(top15["feature"], top15["importance"], color=colors)
        ax.legend(
            handles=[
                Patch(facecolor="#E74C3C", label="Increases Attrition Risk (+)"),
                Patch(facecolor="#2E86AB", label="Decreases Attrition Risk (-)"),
            ],
            loc="lower right",
        )
    else:
        ax.barh(top15["feature"], top15["importance"], color="#2E86AB")
    ax.set_title(f"Top 15 Predictive Features — {best_model_name}", fontsize=13, fontweight="bold")
    ax.set_xlabel("Absolute Coefficient / Importance Magnitude")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    imp_path = figures_dir / "17_ml_top_features.png"
    fig.savefig(imp_path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    saved.append(str(imp_path.relative_to(PROJECT_ROOT)))

    return saved


def train_and_evaluate(
    data_path: Path | str = CLEANED_DATA_PATH,
    models_dir: Path | str = MODELS_DIR,
) -> dict[str, Any]:
    """Train Logistic Regression, Decision Tree, and Random Forest; evaluate and save best model."""
    df = pd.read_csv(data_path)
    X = df[FEATURE_COLUMNS].copy()
    y = df[TARGET_COLUMN].astype(int)

    # Stratified split BEFORE any preprocessing to avoid data leakage
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=RANDOM_STATE
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    candidates = build_candidate_models(random_state=RANDOM_STATE)

    comparison_rows: list[dict[str, Any]] = []
    results_detail: dict[str, dict[str, Any]] = {}
    fitted_pipelines: dict[str, Pipeline] = {}

    for name, clf in candidates.items():
        pipe = Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                ("classifier", clf),
            ]
        )

        # 5-fold stratified cross-validation on training split only
        cv_scores = cross_validate(
            pipe,
            X_train,
            y_train,
            cv=cv,
            scoring=["accuracy", "precision", "recall", "f1", "roc_auc"],
            n_jobs=-1,
        )

        # Fit on full training split and evaluate on held-out test set
        pipe.fit(X_train, y_train)
        y_pred = pipe.predict(X_test)
        y_proba = pipe.predict_proba(X_test)[:, 1]

        metrics = {
            "model": name,
            "cv_roc_auc_mean": round(float(cv_scores["test_roc_auc"].mean()), 4),
            "cv_f1_mean": round(float(cv_scores["test_f1"].mean()), 4),
            "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
            "precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
            "recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
            "f1_score": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_test, y_proba)), 4),
        }
        comparison_rows.append(metrics)

        results_detail[name] = {
            **metrics,
            "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
            "y_proba": y_proba,
        }
        fitted_pipelines[name] = pipe

    comparison_df = pd.DataFrame(comparison_rows).sort_values(
        by=["roc_auc", "f1_score"], ascending=False
    ).reset_index(drop=True)

    # Select best justified model using balanced ranking across ROC-AUC and F1-score
    best_model_name = str(comparison_df.iloc[0]["model"])
    best_pipeline = fitted_pipelines[best_model_name]
    best_importance = _extract_feature_importance(best_pipeline, best_model_name)

    # Also extract Logistic Regression directional coefficients for interpretability
    lr_importance = _extract_feature_importance(
        fitted_pipelines["Logistic Regression"], "Logistic Regression"
    )

    out_dir = Path(models_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    model_path = out_dir / "best_attrition_model.joblib"
    joblib.dump(best_pipeline, model_path)

    comparison_csv_path = out_dir / "model_comparison.csv"
    comparison_df.to_csv(comparison_csv_path, index=False)

    saved_figs = _save_evaluation_figures(
        results_detail, y_test, best_model_name, best_importance
    )

    # Dummy baseline accuracy for context
    majority_baseline_acc = round(float((y_test == 0).mean()), 4)

    metadata = {
        "best_model": best_model_name,
        "selection_criterion": "Highest held-out ROC-AUC and F1-score on stratified 80/20 split with class-balanced training.",
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "test_positive_count": int(y_test.sum()),
        "majority_class_baseline_accuracy": majority_baseline_acc,
        "feature_columns": FEATURE_COLUMNS,
        "numeric_features": NUMERIC_FEATURES,
        "categorical_features": CATEGORICAL_FEATURES,
        "comparison": comparison_df.to_dict(orient="records"),
        "confusion_matrices": {
            name: info["confusion_matrix"] for name, info in results_detail.items()
        },
        "top_15_features_best_model": best_importance.head(15).to_dict(orient="records"),
        "top_15_features_logistic_regression": lr_importance.head(15).to_dict(orient="records"),
        "evaluation_figures": saved_figs,
        "saved_model_path": str(model_path.relative_to(PROJECT_ROOT)),
    }

    metadata_path = out_dir / "model_metadata.json"
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


if __name__ == "__main__":
    summary = train_and_evaluate()
    print("Best model:", summary["best_model"])
    print("Majority baseline accuracy:", summary["majority_class_baseline_accuracy"])
    print("\nModel Comparison:")
    print(pd.DataFrame(summary["comparison"]).to_string(index=False))
    print("\nTop 10 Features (Best Model):")
    print(pd.DataFrame(summary["top_15_features_best_model"]).head(10).to_string(index=False))
