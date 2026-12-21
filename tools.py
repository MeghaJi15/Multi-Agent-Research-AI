
from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize Tavily
api_key = os.getenv("TAVILY_API_KEY")

if not api_key:
    raise ValueError("TAVILY_API_KEY is missing from .env file")

tavily = TavilyClient(api_key=api_key)


# --------------------------------
# Web Search Tool
# --------------------------------

@tool
def web_search(query: str) -> str:
    """
    Search the web for recent and reliable information.
    Returns titles, URLs and snippets.
    """

    try:
        results = tavily.search(
            query=query,
            max_results=5,
            search_depth="basic"
        )

        search_results = results.get("results", [])

        if not search_results:
            return "No search results found."

        out = []

        for r in search_results:
            out.append(
                f"Title: {r.get('title', 'N/A')}\n"
                f"URL: {r.get('url', 'N/A')}\n"
                f"Snippet: {r.get('content', 'N/A')[:300]}\n"
            )

        return "\n--------------------\n".join(out)

    except requests.exceptions.ConnectionError:
        return (
            "ERROR: Cannot connect to Tavily API. "
            "Please check your internet and DNS connection."
        )

    except requests.exceptions.Timeout:
        return "ERROR: Tavily API request timed out."

    except Exception as e:
        return f"Web search failed: {str(e)}"


# --------------------------------
# URL Scraping Tool
# --------------------------------

@tool
def scrape_url(url: str) -> str:
    """
    Scrape and return clean text content
    from a given URL for deeper reading.
    """

    try:
        resp = requests.get(
            url,
            timeout=15,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")

        for tag in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "noscript"
        ]):
            tag.decompose()

        content = soup.get_text(
            separator=" ",
            strip=True
        )

        return content[:5000]

    except requests.exceptions.ConnectionError:
        return "Could not connect to the provided website."

    except requests.exceptions.Timeout:
        return "Website request timed out."

    except Exception as e:
        return f"Could not scrape URL: {str(e)}"
