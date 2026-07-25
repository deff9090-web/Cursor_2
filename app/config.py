from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

from app.runtime import env_file_path, history_file_path


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(env_file_path()),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_vision_model: str = "gpt-4o-mini"
    history_file: str = ""
    history_max_entries: int = 10

    @property
    def history_path(self) -> Path:
        if self.history_file:
            return Path(self.history_file)
        return history_file_path()


settings = Settings()
