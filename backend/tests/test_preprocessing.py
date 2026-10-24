"""Tests for Step 1: Preprocessing pipeline builder and strict no-leakage verification."""
import numpy as np
import pandas as pd
import pytest
from app.models.preprocessing import (
    build_preprocessor,
    build_model_pipeline,
    detect_features,
    SCALE_SENSITIVE_MODELS,
)


def test_preprocessing_fitted_on_train_only():
    """Verify that fitted statistics (median, mean, variance) come STRICTLY from training rows."""
    # Construct a dataset where train and test have clearly distinct statistics
    # Train numeric: [10, 20, 30] -> median = 20, mean = 20, variance = 66.67
    # Test numeric: [1000, np.nan, 3000] -> if leaked, median/mean would be drastically higher
    train_df = pd.DataFrame({
        "num": [10.0, 20.0, 30.0],
        "cat": ["A", "B", "A"],
        "target": [0, 1, 0],
    })
    test_df = pd.DataFrame({
        "num": [1000.0, np.nan, 3000.0],
        "cat": ["B", "A", "C"],  # 'C' is unseen in train
        "target": [1, 0, 1],
    })

    num_cols, cat_cols = detect_features(train_df, "target")
    assert num_cols == ["num"]
    assert cat_cols == ["cat"]

    # Build preprocessor with scaling
    preprocessor = build_preprocessor(num_cols, cat_cols, scale=True)

    # Fit strictly on train
    preprocessor.fit(train_df[num_cols + cat_cols])

    # 1. Check Imputer statistics
    imputer = preprocessor.named_transformers_["num"].named_steps["imputer"]
    assert imputer.statistics_[0] == 20.0, f"Expected train median 20.0, got {imputer.statistics_[0]}"

    # 2. Check Scaler statistics
    scaler = preprocessor.named_transformers_["num"].named_steps["scaler"]
    assert np.isclose(scaler.mean_[0], 20.0), f"Expected train mean 20.0, got {scaler.mean_[0]}"
    assert np.isclose(scaler.var_[0], 66.66666666666667), f"Expected train variance 66.67, got {scaler.var_[0]}"

    # 3. Transform test set and inspect imputation on test row with NaN
    test_transformed = preprocessor.transform(test_df[num_cols + cat_cols])
    # test row 1 had NaN for 'num'. Since it was imputed with train median (20.0),
    # the scaled value should be (20.0 - 20.0) / std = 0.0
    assert np.isclose(test_transformed[1, 0], 0.0), (
        f"Test missing value should be imputed with train median and scaled to 0.0, got {test_transformed[1, 0]}"
    )


def test_scaling_rule_per_model_family():
    """Verify scale=True for LR, KNN, SVM and scale=False for DT, RF, XGB."""
    num_cols = ["f1", "f2"]
    cat_cols = []

    for model_name, expected_scale in SCALE_SENSITIVE_MODELS.items():
        pipe = build_model_pipeline(model_name, num_cols, cat_cols)
        preproc = pipe.named_steps["preprocessor"]
        transformers_dict = {name: trans for name, trans, _ in preproc.transformers}
        has_scaler = "scaler" in transformers_dict["num"].named_steps
        assert has_scaler == expected_scale, (
            f"Model {model_name} expected scaling={expected_scale}, but has_scaler={has_scaler}"
        )


def test_all_six_models_can_fit_and_predict():
    """Verify that all 6 models train and predict on clean tabular data without error."""
    df = pd.DataFrame({
        "age": [25.0, 35.0, 45.0, 20.0, 50.0, 60.0],
        "income": [50000.0, 75000.0, 120000.0, 30000.0, 95000.0, 110000.0],
        "city": ["NY", "SF", "NY", "LA", "SF", "LA"],
        "target": [0, 1, 1, 0, 1, 0],
    })
    num_cols, cat_cols = detect_features(df, "target")

    for model_name in SCALE_SENSITIVE_MODELS.keys():
        pipe = build_model_pipeline(model_name, num_cols, cat_cols)
        pipe.fit(df[num_cols + cat_cols], df["target"])
        preds = pipe.predict(df[num_cols + cat_cols])
        assert len(preds) == len(df), f"{model_name} failed prediction length check"
