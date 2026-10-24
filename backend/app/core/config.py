"""Application configuration."""
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
import os


ROOT_DIR = Path(__file__).resolve().parents[3]  # c:\DS_CP


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "DataSense Research Platform"
    app_version: str = "0.1.0"
    debug: bool = True

    # Paths
    data_dir: Path = ROOT_DIR / "data"
    config_dir: Path = ROOT_DIR / "config"
    docs_dir: Path = ROOT_DIR / "docs"
    results_dir: Path = ROOT_DIR / "results"

    # Database
    database_url: str = f"sqlite:///{ROOT_DIR}/data/datasense.db"

    # CORS
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    # Experiment defaults
    train_ratio: float = 0.6
    val_ratio: float = 0.2
    test_ratio: float = 0.2
    n_seeds: int = 5
    max_dataset_rows: int = 50_000  # cap for large datasets

    # Budget (total runs before warning)
    run_budget: int = 10_000

    @property
    def raw_data_dir(self) -> Path:
        return self.data_dir / "raw"

    @property
    def processed_data_dir(self) -> Path:
        return self.data_dir / "processed"

    @property
    def literature_data_dir(self) -> Path:
        return self.data_dir / "literature"

    def ensure_dirs(self):
        for d in [self.raw_data_dir, self.processed_data_dir,
                  self.literature_data_dir, self.config_dir, self.results_dir]:
            d.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_dirs()
