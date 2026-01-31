BOT_NAME = "IMDB_parser"

SPIDER_MODULES = ["IMDB_parser.spiders"]
NEWSPIDER_MODULE = "IMDB_parser.spiders"

ADDONS = {}

# Obey robots.txt rules
ROBOTSTXT_OBEY = False

# Concurrency and throttling settings
CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = 1

DEFAULT_REQUEST_HEADERS = {
    "User-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.6 Safari/605.1.15"
}

FEEDS = {
    "movies1.csv": {
        "format": "csv",
        "encoding": "utf-8",
        "delimiter": ";",
        "overwrite": True
    }
}

