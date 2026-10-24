"""Shared preprocessing and pipeline builder for all benchmark models.

Rules enforced:
- Fitting is strictly on TRAIN data only.
- Preprocessing steps:
  - Numeric: SimpleImputer(strategy='median'), and StandardScaler() if and only if scale=True.
  - Categorical: SimpleImputer(strategy='most_frequent'), OneHotEncoder(handle_unknown='ignore', sparse_output=False).
- Scale is enabled ONLY for scale-sensitive models: Logistic Regression, KNN, SVM.
- Scale is disabled for tree models: Decision Tree, Random Forest, XGBoost.
"""
from __future__ import annotations

from typing import Any
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from xgboost import XGBClassifier


SCALE_SENSITIVE_MODELS = {
    "Logistic Regression": True,
    "KNN": True,
    "SVM (RBF)": True,
    "Decision Tree": False,
    "Random Forest": False,
    "XGBoost": False,
}


def detect_features(df: pd.DataFrame, target_col: str) -> tuple[list[str], list[str]]:
    """Separates feature columns into numeric and categorical lists, excluding target."""
    features = [c for c in df.columns if c != target_col]
    numeric_features = []
    categorical_features = []

    for col in features:
        if pd.api.types.is_numeric_dtype(df[col]):
            numeric_features.append(col)
        else:
            categorical_features.append(col)

    return numeric_features, categorical_features


def build_preprocessor(
    numeric_features: list[str],
    categorical_features: list[str],
    scale: bool = False,
) -> ColumnTransformer:
    """Constructs a scikit-learn ColumnTransformer for tabular preprocessing."""
    transformers = []

    if numeric_features:
        num_steps = [("imputer", SimpleImputer(strategy="median"))]
        if scale:
            num_steps.append(("scaler", StandardScaler()))
        num_pipeline = Pipeline(steps=num_steps)
        transformers.append(("num", num_pipeline, numeric_features))

    if categorical_features:
        cat_steps = [
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
        cat_pipeline = Pipeline(steps=cat_steps)
        transformers.append(("cat", cat_pipeline, categorical_features))

    return ColumnTransformer(transformers=transformers, remainder="drop")


def get_model_instance(name: str, hyperparameters: dict[str, Any] | None = None) -> BaseEstimator:
    """Instantiates the model with hyperparameters matching config/experiment.yaml."""
    hp = dict(hyperparameters or {})

    if name == "Logistic Regression":
        # Ensure solver and convergence params
        hp.setdefault("C", 1.0)
        hp.setdefault("max_iter", 500)
        hp.setdefault("solver", "lbfgs")
        hp.setdefault("random_state", 42)
        return LogisticRegression(**hp)

    elif name == "KNN":
        hp.setdefault("n_neighbors", 5)
        hp.setdefault("weights", "uniform")
        hp.setdefault("metric", "euclidean")
        return KNeighborsClassifier(**hp)

    elif name == "Decision Tree":
        hp.setdefault("max_depth", 10)
        hp.setdefault("min_samples_split", 5)
        hp.setdefault("random_state", 42)
        return DecisionTreeClassifier(**hp)

    elif name == "Random Forest":
        hp.setdefault("n_estimators", 100)
        hp.setdefault("max_depth", None)
        hp.setdefault("min_samples_split", 2)
        hp.setdefault("random_state", 42)
        hp.setdefault("n_jobs", -1)
        return RandomForestClassifier(**hp)

    elif name == "SVM (RBF)":
        hp.setdefault("C", 1.0)
        hp.setdefault("kernel", "rbf")
        hp.setdefault("gamma", "scale")
        hp.setdefault("probability", True)
        hp.setdefault("random_state", 42)
        return SVC(**hp)

    elif name == "XGBoost":
        hp.setdefault("n_estimators", 100)
        hp.setdefault("max_depth", 6)
        hp.setdefault("learning_rate", 0.1)
        hp.setdefault("subsample", 0.8)
        hp.setdefault("colsample_bytree", 0.8)
        hp.setdefault("random_state", 42)
        hp.setdefault("eval_metric", "mlogloss")
        hp.setdefault("n_jobs", -1)
        # Remove deprecated param if present
        hp.pop("use_label_encoder", None)
        return XGBClassifier(**hp)

    else:
        raise ValueError(f"Unknown model name '{name}'")


def build_model_pipeline(
    model_name: str,
    numeric_features: list[str],
    categorical_features: list[str],
    hyperparameters: dict[str, Any] | None = None,
    scale: bool | None = None,
) -> Pipeline:
    """Constructs a complete Pipeline with shared preprocessor and classifier."""
    if scale is None:
        scale = SCALE_SENSITIVE_MODELS.get(model_name, False)

    preprocessor = build_preprocessor(
        numeric_features=numeric_features,
        categorical_features=categorical_features,
        scale=scale,
    )
    estimator = get_model_instance(model_name, hyperparameters)

    return Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("classifier", estimator),
    ])
