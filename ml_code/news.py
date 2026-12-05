import os

import requests

API_KEY = os.getenv("NEWSAPI_KEY")


def get_news_sentiment(stock):

    if not API_KEY:
        return 0  # no key configured: treat sentiment as neutral

    url = f"https://newsapi.org/v2/everything?q={stock}&apiKey={API_KEY}&pageSize=5"

    try:
        response = requests.get(url)
        data = response.json()

        articles = data.get("articles", [])

        if not articles:
            return 0

        positive_words = ["growth", "profit", "gain", "surge", "beat"]
        negative_words = ["loss", "drop", "fall", "decline", "risk", "investigation"]

        score = 0

        for article in articles:
            title = article.get("title", "").lower()

            if any(word in title for word in positive_words):
                score += 1

            if any(word in title for word in negative_words):
                score -= 1

        # Normalize sentiment
        if score > 0:
            return 1
        elif score < 0:
            return -1
        else:
            return 0

    except Exception as e:
        print("News API error:", e)
        return 0