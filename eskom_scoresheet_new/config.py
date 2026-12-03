"""
Application configuration.

Loads all runtime configuration from environment variables / a .env file
via pydantic-settings. Nothing in this codebase should read os.environ
directly outside of this module — everything else imports `settings`.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

VALID_CATEGORIES: set[str] = {
    "ENG", "SOC", "PLA", "PHY", "MAT", "EVS", "ENP", "EAR", "COM",
    "CHB", "BIO", "AGR", "ANI",
}

VALID_GRADES: set[int] = set(range(4, 13))  # Grades 4-12

# The 13 judging folders this system understands out of the box.
# Extend this list (or override INPUT_FOLDER/JUDGING_FOLDERS via env)
# to add future categories without touching any other module.
#DEFAULT_JUDGING_FOLDERS: list[str] = [f"B{i}" for i in range(1, 14)]
DEFAULT_JUDGING_FOLDERS: list[str] = [f"B-{i}" for i in VALID_CATEGORIES]


class Settings(BaseSettings):
    """Central, validated application configuration."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gemini_api_key: str = Field(..., description="Google Gemini API key")
    gemini_model: str = Field(default="gemini-2.5-flash")

    input_folder: Path = Field(default=Path("./input"))
    output_folder: Path = Field(default=Path("./output"))

    max_workers: int = Field(default=4, ge=1, le=32)
    ocr_confidence_threshold: float = Field(default=90.0, ge=0.0, le=100.0)
    log_level: str = Field(default="INFO")
    api_max_retries: int = Field(default=3, ge=1, le=10)

    judging_folders: list[str] = Field(default_factory=lambda: list(DEFAULT_JUDGING_FOLDERS))

    @field_validator("log_level")
    @classmethod
    def _validate_log_level(cls, v: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        v_upper = v.upper()
        if v_upper not in allowed:
            raise ValueError(f"LOG_LEVEL must be one of {allowed}, got {v!r}")
        return v_upper

    @property
    def workbook_path(self) -> Path:
        return self.output_folder / "JudgingResults.xlsx"

    @property
    def validated_json_path(self) -> Path:
        return self.output_folder / "validated_records.json"

    @property
    def failed_json_path(self) -> Path:
        return self.output_folder / "failed_records.json"

    @property
    def summary_report_path(self) -> Path:
        return self.output_folder / "processing_summary.txt"

    @property
    def logs_folder(self) -> Path:
        return self.output_folder / "logs"

    def ensure_folders(self) -> None:
        """Create output-side folders. Per-judging-folder processed/errors/logs
        subfolders are created lazily in main.py as each B-folder is discovered."""
        self.output_folder.mkdir(parents=True, exist_ok=True)
        self.logs_folder.mkdir(parents=True, exist_ok=True)


def get_settings() -> Settings:
    """Factory so tests can construct Settings without relying on a real .env."""
    return Settings()


try:
    settings = get_settings()
except Exception:  # pragma: no cover - allows import in test contexts without .env
    settings = None  # type: ignore[assignment]
