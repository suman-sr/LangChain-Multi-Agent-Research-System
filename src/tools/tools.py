
from langchain.tools import tool
import requests
from dotenv import load_dotenv
from rich import print
import os
from tavily import TavilyClient
from bs4 import BeautifulSoup
from readability import Document
import trafilatura
import re
from pydantic import BaseModel, Field

load_dotenv()

# Tavily initialization
tavily_api_key = os.getenv("TAVILY_API_KEY")

if not tavily_api_key:
    raise ValueError("TAVILY_API_KEY is missing from .env file")

tavily = TavilyClient(api_key=tavily_api_key)


# 1. Web Search Tool
class WebSearchInput(BaseModel):
    query: str = Field(
        ...,
        description="The research topic or search query."
    )


@tool("web_search", args_schema=WebSearchInput)
def web_search(query: str) -> str:
    """Search the web for recent and reliable information."""

    try:
        result = tavily.search(
            query=query,
            max_results=5
        )

        output = []

        for r in result.get("results", []):
            output.append(
                f"Title: {r.get('title', '')}\n"
                f"URL: {r.get('url', '')}\n"
                f"Snippet: {r.get('content', '')[:500]}"
            )

        return "\n\n----\n\n".join(output) if output else "No results found."

    except Exception as e:
        return f"Search failed: {str(e)}"
# 2. URL Scraping Tool
@tool
def scrape_url(url: str) -> str:
    """
    Scrape and extract clean readable content from a URL.

    Args:
        url: The webpage URL to scrape.
    """

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.google.com/"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        html = response.text

        # Strategy 1: Trafilatura
        extracted = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=True
        )

        if extracted and len(extracted.strip()) > 200:
            cleaned = re.sub(r"\s+", " ", extracted)
            return cleaned[:8000]

        # Strategy 2: Readability
        doc = Document(html)
        clean_html = doc.summary()

        soup = BeautifulSoup(clean_html, "html.parser")

        for tag in soup([
            "script", "style", "nav", "header",
            "footer", "aside", "form"
        ]):
            tag.decompose()

        text = soup.get_text(separator=" ", strip=True)

        if text and len(text.strip()) > 200:
            cleaned = re.sub(r"\s+", " ", text)
            return cleaned[:8000]

        # Strategy 3: BeautifulSoup fallback
        soup = BeautifulSoup(html, "html.parser")

        for tag in soup([
            "script", "style", "nav", "header",
            "footer", "aside", "form"
        ]):
            tag.decompose()

        text = soup.get_text(separator=" ", strip=True)
        cleaned = re.sub(r"\s+", " ", text)

        if cleaned:
            return cleaned[:8000]

        return "Could not extract meaningful content from the page."

    except requests.exceptions.Timeout:
        return "Request timed out while trying to scrape the URL."

    except requests.exceptions.HTTPError as e:
        return f"HTTP error occurred: {str(e)}"

    except Exception as e:
        return f"Could not scrape URL: {str(e)}"
