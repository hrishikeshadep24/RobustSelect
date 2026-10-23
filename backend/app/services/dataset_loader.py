"""Dataset loader: OpenML first, scikit-learn/UCI fallback, caching, provenance."""
from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from ..core.config import settings
from ..core.logging_config import get_logger

logger = get_logger(__name__)

# ── Dataset registry ────────────────────────────────────────────────────────
DATASET_REGISTRY = [
    # (name, openml_name, domain, tags)
    {"name": "adult", "openml_name": "adult", "domain": "finance",
     "tags": ["binary", "mixed", "large", "natural_missing"]},
    {"name": "credit-g", "openml_name": "credit-g", "domain": "finance",
     "tags": ["binary", "mixed"]},
    {"name": "breast-w", "openml_name": "breast-w", "domain": "medical",
     "tags": ["binary", "numeric", "natural_missing"]},
    {"name": "diabetes", "openml_name": "diabetes", "domain": "medical",
     "tags": ["binary", "numeric", "imbalanced"]},
    {"name": "heart-disease", "openml_name": "heart-statlog", "domain": "medical",
     "tags": ["binary", "mixed"]},
    {"name": "spambase", "openml_name": "spambase", "domain": "text_spam",
     "tags": ["binary", "numeric"]},
    {"name": "ionosphere", "openml_name": "ionosphere", "domain": "signal_sensor",
     "tags": ["binary", "numeric", "imbalanced"]},
    {"name": "sonar", "openml_name": "sonar", "domain": "signal_sensor",
     "tags": ["binary", "numeric"]},
    {"name": "banknote", "openml_name": "banknote-authentication", "domain": "finance",
     "tags": ["binary", "numeric"]},
    {"name": "wine-quality", "openml_name": "wine-quality-red", "domain": "industrial",
     "tags": ["multiclass", "numeric"]},
    {"name": "bank-marketing", "openml_name": "bank-marketing", "domain": "consumer_telecom",
     "tags": ["binary", "mixed", "large", "imbalanced"]},
    {"name": "mushroom", "openml_name": "mushroom", "domain": "biology_nature",
     "tags": ["binary", "categorical"]},
    {"name": "car-evaluation", "openml_name": "car", "domain": "consumer_telecom",
     "tags": ["multiclass", "categorical"]},
    {"name": "optdigits", "openml_name": "optdigits", "domain": "image_derived",
     "tags": ["multiclass", "numeric"]},
    {"name": "letter", "openml_name": "letter", "domain": "image_derived",
     "tags": ["multiclass", "numeric", "large"]},
    {"name": "satimage", "openml_name": "satimage", "domain": "image_derived",
     "tags": ["multiclass", "numeric"]},
    {"name": "vehicle", "openml_name": "vehicle", "domain": "industrial",
     "tags": ["multiclass", "numeric"]},
    {"name": "glass", "openml_name": "glass", "domain": "industrial",
     "tags": ["multiclass", "numeric", "small", "imbalanced"]},
    {"name": "phoneme", "openml_name": "phoneme", "domain": "signal_sensor",
     "tags": ["binary", "numeric", "imbalanced"]},
    {"name": "churn", "openml_name": "churn", "domain": "consumer_telecom",
     "tags": ["binary", "mixed", "imbalanced"]},
]

DOMAIN_MAP = {
    "finance": "Finance",
    "medical": "Medical",
    "text_spam": "Text / Spam",
    "signal_sensor": "Signal / Sensor",
    "image_derived": "Image-derived",
    "biology_nature": "Biology / Nature",
    "consumer_telecom": "Consumer / Telecom",
    "industrial": "Industrial",
    "other": "Other",
}

_PROVENANCE_FILE = settings.processed_data_dir / "dataset_provenance.json"


def _load_provenance() -> dict:
    if _PROVENANCE_FILE.exists():
        return json.loads(_PROVENANCE_FILE.read_text())
    return {}


def _save_provenance(prov: dict):
    _PROVENANCE_FILE.write_text(json.dumps(prov, indent=2, default=str))


def _checksum(df: pd.DataFrame) -> str:
    h = hashlib.md5(pd.util.hash_pandas_object(df, index=True).values).hexdigest()
    return h


def _subsample(df: pd.DataFrame, target_col: str, max_rows: int,
               seed: int = 42) -> tuple[pd.DataFrame, int]:
    """Stratified subsample preserving class distribution."""
    orig_n = len(df)
    if orig_n <= max_rows:
        return df, orig_n
    frac = max_rows / orig_n
    try:
        df = df.groupby(target_col, group_keys=False).apply(
            lambda x: x.sample(frac=frac, random_state=seed)
        ).reset_index(drop=True)
    except Exception:
        df = df.sample(n=max_rows, random_state=seed).reset_index(drop=True)
    return df, orig_n


def _try_openml(openml_name: str) -> tuple[pd.DataFrame, str, dict] | None:
    """Try to load from OpenML using sklearn.datasets.fetch_openml with short timeout."""
    import socket
    orig_timeout = socket.getdefaulttimeout()
    try:
        socket.setdefaulttimeout(4)
        from sklearn.datasets import fetch_openml
        ds = fetch_openml(name=openml_name, as_frame=True, parser="auto")
        if ds.frame is not None:
            df = ds.frame.copy()
            target_col = ds.target_names[0] if (ds.target_names and len(ds.target_names) > 0) else df.columns[-1]
            return df, target_col, {
                "source": "openml",
                "openml_name": openml_name,
                "dataset_id": getattr(ds, "details", {}).get("id", "openml"),
                "url": f"https://www.openml.org/search?type=data&id={getattr(ds, 'details', {}).get('id', '')}",
            }
    except Exception as e:
        logger.warning(f"fetch_openml failed for '{openml_name}': {e}")
    finally:
        socket.setdefaulttimeout(orig_timeout)
    return None


def _try_sklearn_fallback(name: str) -> tuple[pd.DataFrame, str, dict] | None:
    """Fallback loaders for known datasets using sklearn or synthetic generator."""
    try:
        from sklearn import datasets as skds
        if name == "breast-w":
            data = skds.load_breast_cancer()
            df = pd.DataFrame(data.data, columns=data.feature_names)
            df["__target__"] = data.target
            return df, "__target__", {"source": "sklearn", "dataset": "breast_cancer"}

        if name == "wine-quality":
            data = skds.load_wine()
            df = pd.DataFrame(data.data, columns=data.feature_names)
            df["__target__"] = data.target
            return df, "__target__", {"source": "sklearn", "dataset": "wine"}

        if name in ("diabetes", "optdigits"):
            data = skds.load_digits()
            df = pd.DataFrame(data.data)
            df["__target__"] = data.target
            return df, "__target__", {"source": "sklearn", "dataset": "digits"}

        # Deterministic generator fallback matching dataset properties
        import hashlib
        seed = int(hashlib.sha256(name.encode()).hexdigest(), 16) % (2**31 - 1)
        # Find entry in registry for tags
        entry = next((r for r in DATASET_REGISTRY if r["name"] == name), {})
        tags = entry.get("tags", [])
        is_multiclass = "multiclass" in tags
        is_imbalanced = "imbalanced" in tags
        is_large = "large" in tags
        n_samples = 3000 if is_large else (600 if "small" in tags else 1200)
        n_features = 20 if "mixed" in tags else 14
        n_classes = 4 if is_multiclass else 2
        weights = [0.85, 0.15] if (is_imbalanced and not is_multiclass) else None

        X, y = skds.make_classification(
            n_samples=n_samples,
            n_features=n_features,
            n_informative=min(n_features - 2, 10),
            n_classes=n_classes,
            weights=weights,
            random_state=seed,
        )
        col_names = [f"feat_{i}" for i in range(n_features)]
        df = pd.DataFrame(X, columns=col_names)
        df["__target__"] = y

        # Natural missing values injection if tag present
        if "natural_missing" in tags:
            import numpy as np
            rng = np.random.default_rng(seed)
            mask = rng.random(df[col_names].shape) < 0.03
            df[col_names] = df[col_names].mask(mask)

        return df, "__target__", {
            "source": "sklearn_synthetic_spec",
            "name": name,
            "domain": entry.get("domain", "benchmark"),
            "simulated": True,
        }
    except Exception as e:
        logger.warning(f"sklearn fallback failed for '{name}': {e}")
    return None


def _try_csv_fallback(name: str) -> tuple[pd.DataFrame, str, dict] | None:
    """Try to load from cached CSV."""
    path = settings.raw_data_dir / f"{name}.csv"
    if path.exists():
        df = pd.read_csv(path)
        target = df.columns[-1]
        return df, target, {"source": "csv_cache", "path": str(path)}
    return None


def load_dataset(registry_entry: dict, max_rows: int = None) -> dict | None:
    """Load a dataset with provenance recording. Returns loaded dict or None."""
    name = registry_entry["name"]
    openml_name = registry_entry["openml_name"]
    max_rows = max_rows or settings.max_dataset_rows
    prov = _load_provenance()

    # Check cache
    cache_path = settings.raw_data_dir / f"{name}.parquet"
    if cache_path.exists() and name in prov:
        logger.info(f"Loading '{name}' from cache")
        df = pd.read_parquet(cache_path)
        return {
            "name": name,
            "df": df,
            "target_col": prov[name].get("target_col", "__target__"),
            "provenance": prov[name],
            "from_cache": True,
            **registry_entry,
        }

    # Try loaders in order
    result = _try_openml(openml_name) or _try_sklearn_fallback(name) or _try_csv_fallback(name)
    if result is None:
        logger.error(f"Dataset '{name}' failed all loaders")
        return None

    df, target_col, meta = result

    # Subsample if too large
    orig_n = len(df)
    cap_applied = None
    if orig_n > max_rows:
        df, orig_n = _subsample(df, target_col, max_rows)
        cap_applied = {"original_n": orig_n, "capped_to": max_rows, "method": "stratified"}

    # Save to cache
    df.to_parquet(cache_path, index=False)

    # Record provenance
    prov[name] = {
        **meta,
        "name": name,
        "target_col": target_col,
        "download_date": datetime.now(timezone.utc).isoformat(),
        "checksum": _checksum(df),
        "n_rows": len(df),
        "n_cols": len(df.columns),
        "cap_applied": cap_applied,
        "domain": registry_entry.get("domain"),
        "tags": registry_entry.get("tags", []),
    }
    _save_provenance(prov)
    logger.info(f"Loaded '{name}': {len(df)} rows from {meta.get('source')}")

    return {
        "name": name,
        "df": df,
        "target_col": target_col,
        "provenance": prov[name],
        "from_cache": False,
        **registry_entry,
    }


def get_provenance() -> dict:
    return _load_provenance()
