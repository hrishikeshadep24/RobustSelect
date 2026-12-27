"""Unit test for external baselines: KNORA-E, KNORA-U, Caruana Greedy Ensemble."""

import numpy as np
from external_baselines import knora_e_predict_proba, knora_u_predict_proba, caruana_greedy_ensemble, _compute_macro_f1

def test_baselines():
    np.random.seed(42)
    n_val, n_test, n_feats, n_classes = 50, 30, 4, 3
    X_val = np.random.randn(n_val, n_feats)
    y_val = np.random.randint(0, n_classes, size=n_val)
    X_test = np.random.randn(n_test, n_feats)
    y_test = np.random.randint(0, n_classes, size=n_test)

    model_names = ["M_A", "M_B", "M_C"]
    val_probs = {}
    test_probs = {}
    for m in model_names:
        v = np.random.uniform(0.1, 1.0, size=(n_val, n_classes))
        v /= v.sum(axis=1, keepdims=True)
        val_probs[m] = v
        t = np.random.uniform(0.1, 1.0, size=(n_test, n_classes))
        t /= t.sum(axis=1, keepdims=True)
        test_probs[m] = t

    # 1. Test KNORA-E
    p_ke = knora_e_predict_proba(X_val, y_val, val_probs, X_test, test_probs, model_names, k=7)
    assert p_ke.shape == (n_test, n_classes), f"KNORA-E shape mismatch: {p_ke.shape}"
    assert np.allclose(p_ke.sum(axis=1), 1.0), "KNORA-E probabilities do not sum to 1"
    f1_ke = _compute_macro_f1(y_test, p_ke)
    assert 0.0 <= f1_ke <= 1.0, f"KNORA-E Macro-F1 out of bounds: {f1_ke}"

    # 2. Test KNORA-U
    p_ku = knora_u_predict_proba(X_val, y_val, val_probs, X_test, test_probs, model_names, k=7)
    assert p_ku.shape == (n_test, n_classes), f"KNORA-U shape mismatch: {p_ku.shape}"
    assert np.allclose(p_ku.sum(axis=1), 1.0), "KNORA-U probabilities do not sum to 1"
    f1_ku = _compute_macro_f1(y_test, p_ku)
    assert 0.0 <= f1_ku <= 1.0, f"KNORA-U Macro-F1 out of bounds: {f1_ku}"

    # 3. Test Caruana
    p_car, weights = caruana_greedy_ensemble(y_val, val_probs, test_probs, model_names, iterations=20)
    assert p_car.shape == (n_test, n_classes), f"Caruana shape mismatch: {p_car.shape}"
    assert np.allclose(p_car.sum(axis=1), 1.0), "Caruana probabilities do not sum to 1"
    assert sum(weights.values()) == 1.0, f"Weights sum mismatch: {sum(weights.values())}"
    f1_car = _compute_macro_f1(y_test, p_car)
    assert 0.0 <= f1_car <= 1.0, f"Caruana Macro-F1 out of bounds: {f1_car}"

    print(f"[PASS] All external baseline unit tests passed successfully!")
    print(f"  Sample F1s: KNORA-E={f1_ke:.4f}, KNORA-U={f1_ku:.4f}, Caruana={f1_car:.4f}")
    print(f"  Caruana bag weights: {weights}")

if __name__ == "__main__":
    test_baselines()
