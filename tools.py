from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv
from rich import print

load_dotenv()

# Initialize Tavily client using the API key stored in the .env file
tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


# Web Search Tool
@tool
def web_search(query: str) -> str:
    """
    Perform a web search using Tavily API and return recent and relevant
    results on a topic.
    Returns Titles, URLs, and Snippets of the top results.
    """
    # Search the web and get the top 5 relevant results
    tavily_results = tavily_client.search(query=query, max_results=5)

    output = []

    # Extract useful information from each search result
    for r in tavily_results["results"]:
        output.append(
            f"Title: {r['title']}\n"
            f"URL: {r['url']}\n"
            f"Snippet: {r['content'][:300]}\n"
        )

    return "\n----------\n".join(output)


# URL Scraping Tool
@tool
def scrape_url(url: str) -> str:
    """Scrape and return clean text content from a given URL for deeper reading."""
    try:
        # Request the webpage using a browser-like User-Agent
        resp = requests.get(
            url,
            timeout=8,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        # Parse the HTML content using BeautifulSoup
        soup = BeautifulSoup(resp.text, "html.parser")

        # Remove elements that usually don't contain useful article content
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()

        # Extract clean text and limit the output to 3000 characters
        return soup.get_text(separator=" ", strip=True)[:3000]

    except Exception as e:
        return f"Could not scrape URL: {str(e)}"


# print(web_search.invoke("latest advancements in AI technology"))

# print(scrape_url.invoke("https://www.cricketnews.com/en/cricket/news/ajit-agarkar-bcci-chief-selector-future-vvs-laxman-rohit-sharma/48ad7b1d2e78cba1f05474e3"))