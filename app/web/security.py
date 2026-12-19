
import re


PUBLIC_TOPICS = {
    "conversion_counting": {
        "keywords": (
            "conversion counting",
            "counting method",
            "one per click",
            "many per click",
            "conversion tracking"
        ),
        "query": (
            "Google Ads conversion counting options "
            "one versus every conversion official documentation"
        )
    },

    "landing_pages": {
        "keywords": (
            "landing page",
            "final url",
            "landing page experience"
        ),
        "query": (
            "Google Ads landing page experience "
            "optimization official documentation"
        )
    },

    "target_cpa": {
        "keywords": (
            "target cpa",
            "smart bidding",
            "bidding strategy"
        ),
        "query": (
            "Google Ads target CPA smart bidding "
            "official documentation"
        )
    },

    "ga4": {
        "keywords": (
            "ga4",
            "google analytics",
            "source medium",
            "attribution"
        ),
        "query": (
            "Google Analytics 4 traffic acquisition "
            "source medium attribution documentation"
        )
    },

    "keywords": {
        "keywords": (
            "keyword",
            "negative keyword",
            "match type"
        ),
        "query": (
            "Google Ads keyword match types "
            "negative keywords official documentation"
        )
    },

    "cpa": {
        "keywords": (
            "cpa",
            "cost per conversion",
            "cost per acquisition"
        ),
        "query": (
            "Google Ads cost per conversion "
            "optimization official documentation"
        )
    }
}


def is_public_research(question):

    question = question.lower()

    phrases = (
        "search the web",
        "search online",
        "public research",
        "public information",
        "official documentation",
        "search the internet",
        "google documentation",
        "look up online",
        "web search"
    )

    return any(
        phrase in question
        for phrase in phrases
    )


def select_public_topic(question):

    question = question.lower()

    for topic, config in PUBLIC_TOPICS.items():

        for keyword in config["keywords"]:

            if re.search(
                rf"\b{re.escape(keyword)}\b",
                question
            ):
                return topic

    return None


def get_public_query(topic):

    if topic not in PUBLIC_TOPICS:
        raise ValueError(
            "Unsupported public research topic"
        )

    return PUBLIC_TOPICS[topic]["query"]
