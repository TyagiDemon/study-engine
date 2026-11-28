"""Summarize the editions and editorial history in the current checkout."""
from collections import Counter
import json

from build import load_articles, load_history


def report():
    articles = load_articles()
    history = load_history(articles)
    editions = [{**article.record(), **history["editions"][article.id]} for article in articles]
    return {
        "difficulty_distribution": dict(Counter(article.difficulty for article in articles)),
        "reading_time_distribution": dict(sorted(Counter(article.minutes for article in articles).items())),
        "topic_distribution": dict(Counter(article.category for article in articles)),
        "format_distribution": dict(Counter(edition["format"] for edition in editions)),
        "underrepresented": history["underrepresented"],
        "feedback": history["feedback"],
        "editions": editions,
    }


if __name__ == "__main__":
    print(json.dumps(report(), ensure_ascii=False, indent=2))
