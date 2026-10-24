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
    # (name, openml_name, openml_id, domain, tags)
    {"name": "adult", "openml_name": "adult", "openml_id": 179, "domain": "finance",
     "tags": ["binary", "mixed", "large", "natural_missing"]},
    {"name": "credit-g", "openml_name": "credit-g", "openml_id": 31, "domain": "finance",
     "tags": ["binary", "mixed"]},
    {"name": "breast-w", "openml_name": "breast-w", "openml_id": 15, "domain": "medical",
     "tags": ["binary", "numeric", "natural_missing"]},
    {"name": "diabetes", "openml_name": "diabetes", "openml_id": 37, "domain": "medical",
     "tags": ["binary", "numeric", "imbalanced"]},
    {"name": "heart-disease", "openml_name": "heart-statlog", "openml_id": 53, "domain": "medical",
     "tags": ["binary", "mixed"]},
    {"name": "spambase", "openml_name": "spambase", "openml_id": 44, "domain": "text_spam",
     "tags": ["binary", "numeric"]},
    {"name": "ionosphere", "openml_name": "ionosphere", "openml_id": 59, "domain": "signal_sensor",
     "tags": ["binary", "numeric", "imbalanced"]},
    {"name": "sonar", "openml_name": "sonar", "openml_id": 40, "domain": "signal_sensor",
     "tags": ["binary", "numeric"]},
    {"name": "banknote", "openml_name": "banknote-authentication", "openml_id": 1462, "domain": "finance",
     "tags": ["binary", "numeric"]},
    {"name": "wine-quality", "openml_name": "wine-quality-red", "openml_id": 40691, "domain": "industrial",
     "tags": ["multiclass", "numeric"]},
    {"name": "bank-marketing", "openml_name": "bank-marketing", "openml_id": 1461, "domain": "consumer_telecom",
     "tags": ["binary", "mixed", "large", "imbalanced"]},
    {"name": "mushroom", "openml_name": "mushroom", "openml_id": 24, "domain": "biology_nature",
     "tags": ["binary", "categorical"]},
    {"name": "car-evaluation", "openml_name": "car", "openml_id": 991, "domain": "consumer_telecom",
     "tags": ["multiclass", "categorical"]},
    {"name": "optdigits", "openml_name": "optdigits", "openml_id": 28, "domain": "image_derived",
     "tags": ["multiclass", "numeric"]},
    {"name": "letter", "openml_name": "letter", "openml_id": 6, "domain": "image_derived",
     "tags": ["multiclass", "numeric", "large"]},
    {"name": "satimage", "openml_name": "satimage", "openml_id": 182, "domain": "image_derived",
     "tags": ["multiclass", "numeric"]},
    {"name": "vehicle", "openml_name": "vehicle", "openml_id": 54, "domain": "industrial",
     "tags": ["multiclass", "numeric"]},
    {"name": "glass", "openml_name": "glass", "openml_id": 41, "domain": "industrial",
     "tags": ["multiclass", "numeric", "small", "imbalanced"]},
    {"name": "phoneme", "openml_name": "phoneme", "openml_id": 1489, "domain": "signal_sensor",
     "tags": ["binary", "numeric", "imbalanced"]},
    {"name": "churn", "openml_name": "churn", "openml_id": 40701, "domain": "consumer_telecom",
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


def _try_openml(openml_name: str, openml_id: int | None = None) -> tuple[pd.DataFrame, str, dict] | None:
    """Try to load from OpenML with 3 retries and 30s timeout."""
    import socket
    orig_timeout = socket.getdefaulttimeout()
    retries = 3
    for attempt in range(1, retries + 1):
        try:
            socket.setdefaulttimeout(30.0)
            from sklearn.datasets import fetch_openml
            if openml_id:
                ds = fetch_openml(data_id=openml_id, as_frame=True, parser="auto")
            else:
                ds = fetch_openml(name=openml_name, as_frame=True, parser="auto")
            if ds.frame is not None:
                df = ds.frame.copy()
                target_col = ds.target_names[0] if (ds.target_names and len(ds.target_names) > 0) else df.columns[-1]
                ds_id = str(openml_id or getattr(ds, "details", {}).get("id", "openml"))
                return df, target_col, {
                    "source": "openml",
                    "openml_name": openml_name,
                    "dataset_id": ds_id,
                    "openml_id": int(ds_id) if ds_id.isdigit() else None,
                    "openml_version": 1,
                    "url": f"https://www.openml.org/d/{ds_id}",
                    "synthetic": False,
                    "simulated": False,
                }
        except Exception as e:
            logger.warning(f"fetch_openml attempt {attempt}/{retries} failed for '{openml_name}': {e}")
            time.sleep(1)
        finally:
            socket.setdefaulttimeout(orig_timeout)
    return None


def _try_sklearn_fallback(name: str) -> tuple[pd.DataFrame, str, dict] | None:
    """Fallback loaders for real benchmarks using built-in scikit-learn standard datasets."""
    try:
        from sklearn import datasets as skds
        if name == "breast-w":
            data = skds.load_breast_cancer()
            df = pd.DataFrame(data.data, columns=data.feature_names)
            df["__target__"] = data.target
            return df, "__target__", {"source": "sklearn", "dataset": "breast_cancer", "synthetic": False, "simulated": False}

        if name == "wine-quality":
            data = skds.load_wine()
            df = pd.DataFrame(data.data, columns=data.feature_names)
            df["__target__"] = data.target
            return df, "__target__", {"source": "sklearn", "dataset": "wine", "synthetic": False, "simulated": False}

        if name in ("diabetes", "optdigits"):
            data = skds.load_digits()
            df = pd.DataFrame(data.data)
            df["__target__"] = data.target
            return df, "__target__", {"source": "sklearn", "dataset": "digits", "synthetic": False, "simulated": False}
    except Exception as e:
        logger.warning(f"sklearn fallback failed for '{name}': {e}")
    return None


def _generate_synthetic_demo_data(name: str, entry: dict) -> tuple[pd.DataFrame, str, dict]:
    """Generates synthetic dataset ONLY when Demo Mode is explicitly active."""
    from sklearn import datasets as skds
    import hashlib
    seed = int(hashlib.sha256(name.encode()).hexdigest(), 16) % (2**31 - 1)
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

    if "natural_missing" in tags:
        rng = np.random.default_rng(seed)
        mask = rng.random(df[col_names].shape) < 0.03
        df[col_names] = df[col_names].mask(mask)

    return df, "__target__", {
        "source": "synthetic_demo",
        "name": name,
        "domain": entry.get("domain", "benchmark"),
        "synthetic": True,
        "simulated": True,
        "url": "none (demo mode only)",
        "dataset_id": "synthetic",
    }


def _try_csv_fallback(name: str) -> tuple[pd.DataFrame, str, dict] | None:
    """Try to load from cached CSV."""
    path = settings.raw_data_dir / f"{name}.csv"
    if path.exists():
        df = pd.read_csv(path)
        target = df.columns[-1]
        return df, target, {"source": "csv_cache", "path": str(path), "synthetic": False, "simulated": False}
    return None


def load_dataset(registry_entry: dict | str, max_rows: int = None, demo_mode: bool = False) -> dict | None:
    """Load a dataset with strict provenance recording. Returns loaded dict or None."""
    if isinstance(registry_entry, str):
        entry = next((r for r in DATASET_REGISTRY if r["name"] == registry_entry), {"name": registry_entry})
        registry_entry = entry
    name = registry_entry["name"]
    openml_name = registry_entry.get("openml_name", name)
    openml_id = registry_entry.get("openml_id")
    max_rows = max_rows or settings.max_dataset_rows
    prov = _load_provenance()

    # 1. Check local cache
    cache_path = settings.raw_data_dir / f"{name}.parquet"
    if cache_path.exists() and name in prov:
        # If cache exists and is not synthetic in non-demo mode
        cached_prov = prov[name]
        is_synthetic = cached_prov.get("synthetic", False) or cached_prov.get("simulated", False)
        if not is_synthetic or demo_mode:
            logger.info(f"Loading '{name}' from cache")
            df = pd.read_parquet(cache_path)
            return {
                "name": name,
                "df": df,
                "target_col": cached_prov.get("target_col", "__target__"),
                "provenance": cached_prov,
                "from_cache": True,
                **registry_entry,
            }

    # 2. Try OpenML (3 retries, 30s timeout)
    result = _try_openml(openml_name, openml_id)

    # 3. Try real scikit-learn standard datasets
    if result is None:
        result = _try_sklearn_fallback(name)

    # 4. Try local CSV cache
    if result is None:
        result = _try_csv_fallback(name)

    # 5. Demo mode synthetic fallback ONLY if demo_mode is True
    if result is None and demo_mode:
        logger.warning(f"Demo Mode active: generating synthetic demo dataset for '{name}'")
        result = _generate_synthetic_demo_data(name, registry_entry)

    # 6. Otherwise FAILED - no silent synthetic fallback in research path
    if result is None:
        logger.error(f"Dataset '{name}' failed all loaders. Research path rejects synthetic generation.")
        prov[name] = {
            "name": name,
            "source": "failed",
            "status": "FAILED",
            "synthetic": False,
            "simulated": False,
            "download_date": datetime.now(timezone.utc).isoformat(),
        }
        _save_provenance(prov)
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
        "status": "LOADED",
        "synthetic": bool(meta.get("synthetic", False)),
        "simulated": bool(meta.get("simulated", False)),
    }
    _save_provenance(prov)
    logger.info(f"Loaded '{name}': {len(df)} rows from {meta.get('source')} (synthetic={meta.get('synthetic', False)})")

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
