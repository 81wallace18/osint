import random
import requests
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests.exceptions # Import specific exception
from src.robin.constants import USER_AGENTS, TOR_PROXIES


def scrape_single(url_data):
    """
    Scrapes a single URL.
    If the URL is an onion site, routes the request through Tor.
    Returns a tuple (url, scraped_text).
    """
    url = url_data['link']
    use_tor = ".onion" in url
    proxies = None
    if use_tor:
        proxies = TOR_PROXIES
    headers = {
        "User-Agent": random.choice(USER_AGENTS)
    }
    try:
        response = requests.get(url, headers=headers, proxies=proxies, timeout=30)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, "html.parser")
            scraped_text = url_data['title'] + soup.get_text().replace('\n', ' ').replace('\r', '')
        else:
            scraped_text = url_data['title']
    except requests.exceptions.RequestException as e:
        scraped_text = url_data['title']

    return url, scraped_text


def scrape_multiple(urls_data, max_workers=5):
    """
    Scrapes multiple URLs concurrently using a thread pool.

    Parameters:
      - urls_data: list of URLs to scrape.
      - max_workers: number of concurrent threads for scraping.

    Returns:
      A dictionary mapping each URL to its scraped content.
    """
    results = {}
    max_chars = 1200 # Taking first n chars from the scraped data
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_url = {
            executor.submit(scrape_single, url_data): url_data
            for url_data in urls_data
        }
        for future in as_completed(future_to_url):
            url, content = future.result()
            if len(content) > max_chars:
                content = content[:max_chars]
            results[url] = content
    return results