import httpx
from bs4 import BeautifulSoup

from app.models.schemas import ParsedContent


class ParserService:
    USER_AGENT = (
        "Mozilla/5.0 (compatible; CompetitorMonitorBot/1.0; +https://example.com/bot)"
    )
    TIMEOUT = 15.0

    async def fetch_and_parse(self, url: str) -> ParsedContent:
        async with httpx.AsyncClient(
            follow_redirects=True,
            timeout=self.TIMEOUT,
            headers={"User-Agent": self.USER_AGENT},
        ) as client:
            response = await client.get(url)
            response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        title = ""
        if soup.title and soup.title.string:
            title = soup.title.string.strip()

        h1_tag = soup.find("h1")
        h1 = h1_tag.get_text(strip=True) if h1_tag else ""

        first_paragraph = ""
        for p in soup.find_all("p"):
            text = p.get_text(strip=True)
            if len(text) > 30:
                first_paragraph = text
                break

        return ParsedContent(
            title=title or "—",
            h1=h1 or "—",
            first_paragraph=first_paragraph or "—",
        )
