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
    competitor_urls: str = "https://example.com,https://www.wikipedia.org"
    selenium_headless: bool = True
    selenium_page_load_timeout: int = 20

    @property
    def history_path(self) -> Path:
        if self.history_file:
            return Path(self.history_file)
        return history_file_path()

    @property
    def competitor_url_list(self) -> list[str]:
        if not self.competitor_urls.strip():
            return []
        return [url.strip() for url in self.competitor_urls.split(",") if url.strip()]


settings = Settings()
