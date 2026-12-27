"""External Baselines: KNORA-E, KNORA-U, and Caruana Greedy Ensemble Selection.

References:
- Ko, Sabourin, Britto (2008). From dynamic classifier selection to dynamic ensemble selection. Pattern Recognition.
- Cruz et al. (2018). DES-lib: A Dynamic ensemble selection library in Python. JMLR.
- Caruana, Niculescu-Mizil, Crew, Ksikes (2004). Ensemble selection from libraries of models. ICML.
"""

from __future__ import annotations

from typing import Any
import numpy as np
from sklearn.metrics import f1_score
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler


def _compute_macro_f1(y_true: np.ndarray, prob_matrix: np.ndarray) -> float:
    """Computes unweighted Macro-F1 from probability matrix."""
    preds = np.argmax(prob_matrix, axis=1)
    return float(f1_score(y_true, preds, average="macro", zero_division=0))


def knora_e_predict_proba(
    X_val_proc: np.ndarray,
    y_val: np.ndarray,
    val_probs: dict[str, np.ndarray],
    X_test_proc: np.ndarray,
    test_probs: dict[str, np.ndarray],
    model_names: list[str],
    k: int = 7,
) -> np.ndarray:
    """
    KNORA-E (k-Nearest Oracle Eliminate):
    For each test query, identify classifiers with 100% accuracy on its k validation neighbors.
    If none, dynamic relaxation decreases neighborhood to k-1 down to 1.
    If none at k=1, fallback to uniform voting across all candidate models.
    """
    n_test = len(X_test_proc)
    first_model = model_names[0]
    n_classes = test_probs[first_model].shape[1]

    # Precompute validation discrete predictions for each model
    val_preds = {m: np.argmax(val_probs[m], axis=1) for m in model_names}

    # Ensure k does not exceed validation set size
    effective_k = min(k, len(X_val_proc))

    # Standardize feature matrices for distance metric
    scaler = StandardScaler()
    X_val_scaled = scaler.fit_transform(X_val_proc)
    X_test_scaled = scaler.transform(X_test_proc)

    nn = NearestNeighbors(n_neighbors=effective_k, metric="euclidean")
    nn.fit(X_val_scaled)
    distances, indices = nn.kneighbors(X_test_scaled)

    final_probs = np.zeros((n_test, n_classes), dtype=float)

    for i in range(n_test):
        neighbor_indices = indices[i]
        neighbor_y = y_val[neighbor_indices]

        selected_models = []
        # Dynamic relaxation: try from effective_k down to 1
        for current_k in range(effective_k, 0, -1):
            sub_neighbors = neighbor_indices[:current_k]
            sub_y = neighbor_y[:current_k]

            perfect_models = []
            for m in model_names:
                m_preds = val_preds[m][sub_neighbors]
                if np.all(m_preds == sub_y):
                    perfect_models.append(m)

            if len(perfect_models) > 0:
                selected_models = perfect_models
                break

        # If still empty, fallback to all models
        if len(selected_models) == 0:
            selected_models = list(model_names)

        # Average probabilities of selected models for sample i
        sample_prob = np.mean([test_probs[m][i] for m in selected_models], axis=0)
        final_probs[i] = sample_prob

    return final_probs


def knora_u_predict_proba(
    X_val_proc: np.ndarray,
    y_val: np.ndarray,
    val_probs: dict[str, np.ndarray],
    X_test_proc: np.ndarray,
    test_probs: dict[str, np.ndarray],
    model_names: list[str],
    k: int = 7,
) -> np.ndarray:
    """
    KNORA-U (k-Nearest Oracle Union):
    For each test query, classifiers with at least one correct prediction in its k validation neighbors
    are selected. Vote weight equals the number of correct neighbors, normalized to sum to 1.
    If all classifiers have 0 correct, fallback to uniform voting across all candidate models.
    """
    n_test = len(X_test_proc)
    first_model = model_names[0]
    n_classes = test_probs[first_model].shape[1]

    val_preds = {m: np.argmax(val_probs[m], axis=1) for m in model_names}
    effective_k = min(k, len(X_val_proc))

    scaler = StandardScaler()
    X_val_scaled = scaler.fit_transform(X_val_proc)
    X_test_scaled = scaler.transform(X_test_proc)

    nn = NearestNeighbors(n_neighbors=effective_k, metric="euclidean")
    nn.fit(X_val_scaled)
    distances, indices = nn.kneighbors(X_test_scaled)

    final_probs = np.zeros((n_test, n_classes), dtype=float)

    for i in range(n_test):
        neighbor_indices = indices[i]
        neighbor_y = y_val[neighbor_indices]

        weights = []
        for m in model_names:
            m_preds = val_preds[m][neighbor_indices]
            correct_count = int(np.sum(m_preds == neighbor_y))
            weights.append(correct_count)

        total_weight = sum(weights)
        if total_weight == 0:
            # Fallback to uniform voting
            norm_weights = np.ones(len(model_names)) / len(model_names)
        else:
            norm_weights = np.array(weights, dtype=float) / total_weight

        # Weighted combination of probabilities for sample i
        sample_prob = sum(norm_weights[j] * test_probs[m][i] for j, m in enumerate(model_names))
        final_probs[i] = sample_prob

    return final_probs


def caruana_greedy_ensemble(
    y_val: np.ndarray,
    val_probs: dict[str, np.ndarray],
    test_probs: dict[str, np.ndarray],
    model_names: list[str],
    iterations: int = 20,
) -> tuple[np.ndarray, dict[str, float]]:
    """
    Caruana Greedy Forward Ensemble Selection with Replacement (ICML 2004):
    Iteratively adds the model that maximizes validation Macro-F1.
    Returns:
        final_test_probs: (N_test, n_classes) array
        final_weights: dict mapping model name to integer bag weight (fraction of total iterations)
    """
    n_test = len(test_probs[model_names[0]])
    n_classes = test_probs[model_names[0]].shape[1]

    selected_models: list[str] = []
    current_val_sum = np.zeros_like(val_probs[model_names[0]])

    for step in range(1, iterations + 1):
        best_model = None
        best_f1 = -1.0

        for m in model_names:
            trial_sum = current_val_sum + val_probs[m]
            trial_avg = trial_sum / step
            score = _compute_macro_f1(y_val, trial_avg)

            # Deterministic maximization
            if score > best_f1:
                best_f1 = score
                best_model = m

        if best_model is None:
            best_model = model_names[0]

        selected_models.append(best_model)
        current_val_sum += val_probs[best_model]

    # Compute final bag weights
    weights = {m: selected_models.count(m) / iterations for m in model_names}

    # Generate final test probability matrix
    final_test_probs = sum(weights[m] * test_probs[m] for m in model_names)

    return final_test_probs, weights
