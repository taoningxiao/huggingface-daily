import requests
from dataclasses import dataclass, field
from loguru import logger


@dataclass
class HFPaper:
    title: str
    arxiv_id: str
    abstract: str
    authors: list[str]
    upvotes: int
    hf_url: str
    arxiv_url: str
    summary_zh: str = ""


def fetch_daily_papers(date_str: str, top_n: int = 10) -> list[HFPaper]:
    url = f"https://huggingface.co/api/daily_papers?date={date_str}"
    headers = {"User-Agent": "huggingface-daily/1.0 (https://github.com)"}

    try:
        resp = requests.get(url, headers=headers, timeout=30)
        if resp.status_code == 404:
            logger.warning(f"No papers found for {date_str} (404).")
            return []
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        logger.error(f"Failed to fetch papers: {e}")
        return []

    if not data:
        logger.info(f"Empty response for {date_str}.")
        return []

    data.sort(key=lambda item: item["paper"].get("upvotes", 0), reverse=True)

    papers = []
    for item in data[:top_n]:
        p = item["paper"]
        arxiv_id = p.get("id", "")
        authors = [a["name"] for a in p.get("authors", [])]
        papers.append(
            HFPaper(
                title=p.get("title", ""),
                arxiv_id=arxiv_id,
                abstract=p.get("summary", ""),
                authors=authors,
                upvotes=p.get("upvotes", 0),
                hf_url=f"https://huggingface.co/papers/{arxiv_id}",
                arxiv_url=f"https://arxiv.org/abs/{arxiv_id}",
            )
        )

    logger.info(f"Fetched {len(papers)} papers for {date_str}.")
    return papers
