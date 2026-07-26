import asyncio

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

from app.config import settings
from app.models.schemas import ParsedContent


class ParserService:
    USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )

    def _create_driver(self) -> webdriver.Chrome:
        options = Options()
        if settings.selenium_headless:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        options.add_argument(f"user-agent={self.USER_AGENT}")
        options.add_argument("--lang=ru-RU,ru,en-US,en")
        options.page_load_strategy = "normal"
        return webdriver.Chrome(options=options)

    def _parse_html(self, html: str) -> ParsedContent:
        soup = BeautifulSoup(html, "html.parser")

        title = ""
        if soup.title and soup.title.string:
            title = soup.title.string.strip()

        h1_tag = soup.find("h1")
        h1 = h1_tag.get_text(strip=True) if h1_tag else ""

        first_paragraph = ""
        for paragraph in soup.find_all("p"):
            text = paragraph.get_text(strip=True)
            if len(text) > 30:
                first_paragraph = text
                break

        if not first_paragraph:
            meta_desc = soup.find("meta", attrs={"name": "description"})
            if meta_desc and meta_desc.get("content"):
                first_paragraph = meta_desc["content"].strip()

        return ParsedContent(
            title=title or "—",
            h1=h1 or "—",
            first_paragraph=first_paragraph or "—",
        )

    def _fetch_and_parse_sync(self, url: str) -> ParsedContent:
        driver = self._create_driver()
        timeout = settings.selenium_page_load_timeout
        try:
            driver.set_page_load_timeout(timeout)
            driver.get(url)
            WebDriverWait(driver, timeout).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            return self._parse_html(driver.page_source)
        finally:
            driver.quit()

    async def fetch_and_parse(self, url: str) -> ParsedContent:
        return await asyncio.to_thread(self._fetch_and_parse_sync, url)

    async def fetch_and_parse_many(self, urls: list[str]) -> list[tuple[str, ParsedContent]]:
        results: list[tuple[str, ParsedContent]] = []
        for url in urls:
            parsed = await self.fetch_and_parse(url)
            results.append((url, parsed))
        return results
