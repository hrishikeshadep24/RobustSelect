"""Phase 1 state model."""
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime, timezone
import json


class Phase1State(SQLModel, table=True):
    __tablename__ = "phase1_state"

    id: int = Field(default=1, primary_key=True)
    locked: bool = False
    locked_at: Optional[datetime] = None
    config_version: Optional[str] = None
    git_commit: Optional[str] = None
    # JSON serialized checklist
    checklist_json: str = Field(default="{}")

    @property
    def checklist(self) -> dict:
        return json.loads(self.checklist_json)

    def set_checklist(self, data: dict):
        self.checklist_json = json.dumps(data)


class PaperNote(SQLModel, table=True):
    __tablename__ = "paper_notes"

    paper_id: str = Field(primary_key=True)
    reading_status: str = "unread"
    user_notes: str = ""
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class DatasetOverride(SQLModel, table=True):
    __tablename__ = "dataset_overrides"

    dataset_name: str = Field(primary_key=True)
    forced_action: str  # "keep" or "drop"
    reason: str = ""
    is_unseen: bool = False
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
