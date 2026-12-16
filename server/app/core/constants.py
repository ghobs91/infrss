"""
Application constants
"""

import ipaddress
from datetime import timedelta
from pathlib import Path
from tempfile import gettempdir

# RSS Feed Constants
DEFAULT_RSS_TIMEOUT = 30  # seconds - reduced from 180s to prevent connection exhaustion

# Meilisearch Key Constants
MEILISEARCH_SEARCH_ACTION = "search"  # The only action a publicly exposed key may carry
MEILISEARCH_DEFAULT_SEARCH_KEY_NAME = "Default Search API Key"  # Created by Meilisearch on first boot

# Supabase Storage Constants
FAVICONS_BUCKET_NAME = "favicons"  # Public bucket; API serves /storage/v1/object/public/favicons/<path>
FAVICON_MAX_PX = 256  # Stored favicons are PNGs fitted within this square (crisp at 80px @3x)
FAVICON_MAX_INPUT_BYTES = 25 * 1024 * 1024  # Refuse to decode/rasterize source images larger than this
FAVICON_CACHE_CONTROL_SECONDS = 365 * 24 * 60 * 60  # Object keys are uuid4, so content is immutable
FAVICON_CONTENT_TYPE = "image/png"
FAVICON_BACKFILL_CONCURRENCY = 8  # Parallel download/convert/upload workers during backfill
FAVICON_BACKFILL_SYNC_BATCH = 200  # Feeds per Meilisearch batch after backfill
FAVICON_ORPHAN_GRACE_HOURS = 24  # Never sweep objects newer than this (upload precedes the feeds row update)
FAVICON_STORAGE_LIST_PAGE = 100  # Storage list/remove page size

# Taskiq Constants
TASKIQ_METRICS_DIR = Path(gettempdir()) / "taskiq_worker"  # Prometheus multiprocess metrics dir

# OPML Import Constants
MAX_OPML_FILE_SIZE_MB = 5  # Maximum OPML file size (50MB)
OPML_IMPORT_TASK_TTL_SECONDS = 24 * 60 * 60  # Redis TTL for import tasks (24 hours)
SUPPORTED_OPML_EXTENSIONS = (".opml", ".xml")  # Allowed file extensions

# Environment Configuration
SHOW_DOCS_ENVIRONMENTS = (
    "development",
    "staging",
    "local",
)  # Environments to show API docs

# Feed Refresh Intervals (in minutes)
MIN_REFRESH_INTERVAL_MINUTES = 1
DEFAULT_REFRESH_INTERVAL_MINUTES = 35
MAX_REFRESH_INTERVAL_MINUTES = 24 * 60  # 1 day
MAX_ERROR_BACKOFF_MINUTES = 12 * 60

# Primary-Source Catalog (app/services/catalog/)
# A candidate feed is rejected once more than this fraction of its items link off the entity's
# own domain - the signal that it curates/aggregates third-party reporting rather than publishing
# primary material.
CATALOG_OUTBOUND_THIRD_PARTY_RATIO = 0.05
# Newsroom-style pages scanned, in order, for <link rel="alternate"> feed declarations.
CATALOG_AUTODISCOVERY_PATHS = (
    "/newsroom",
    "/news",
    "/press",
    "/press-releases",
    "/media",
    "/media-centre",
    "/media-center",
    "/news-and-events",
    "/news-events",
    "/investors",
    "/blog",
    "/stories",
    "/company/news",
    "/about/news",
)
# Well-known feed endpoints probed when a page advertises no feed of its own.
CATALOG_PROBE_PATHS = (
    "/feed",
    "/feed/",
    "/rss",
    "/rss/",
    "/rss.xml",
    "/feed.xml",
    "/atom",
    "/atom.xml",
    "/index.xml",
    "/news/feed",
    "/news/feed/",
    "/news/rss",
    "/news/rss.xml",
    "/newsroom/rss",
    "/newsroom/feed",
    "/newsroom/feed/",
    "/press/feed",
    "/press-releases/feed",
    "/press-releases/rss",
    "/press-releases.xml",
    "/blog/feed",
    "/blog/rss.xml",
    "/blog/atom.xml",
    "/blog/feed/",
    "/media/feed",
    "/media/rss",
    "/media-centre/feed",
)
# Newsroom-style subdomains tried when the canonical domain advertises no feed.
CATALOG_DISCOVERY_SUBDOMAINS = ("newsroom", "press", "news")
CATALOG_SUBDOMAIN_PROBE_PATHS = ("", "/feed", "/rss", "/rss.xml")
# Feed-hosting CDNs whose host may serve any entity's own feed without breaking domain
# alignment. Company-owned alternate newsroom/blog domains belong on the entity itself
# (primary_entities.feed_hosts), not here.
CATALOG_ALLOWED_FEED_HOSTS = ("feedburner.com", "feedpress.me")

# User-facing feed discovery (app/services/feeds/discovery.py)
# Runs the ladder a web feed finder uses for a URL pasted into Discover: treat it as a feed, then
# read the page and its parents for feed declarations, scan links/sitemap, probe well-known
# suffixes, follow blog-platform hints, and finally try third-party feed hosts.
# Paths appended to a site or section URL, in probe order.
FEED_DISCOVERY_SUFFIXES = (
    "/feed",
    "/feed/",
    "/rss",
    "/rss/",
    "/rss.xml",
    "/feed.xml",
    "/atom.xml",
    "/index.xml",
    "/feed/atom/",
    "/feeds/posts/default",
)
# Feed endpoints that live on a query parameter rather than a path.
FEED_DISCOVERY_QUERY_SUFFIXES = ("?feed=rss2", "?feed=atom", "?format=rss")
# Sections that usually host a site's feed.
FEED_DISCOVERY_BLOG_PATHS = ("/blog", "/news", "/articles", "/posts", "/writing", "/journal")
# Suffixes probed against a discovered blog/news section, which are usually CMS feed paths.
FEED_DISCOVERY_BLOG_SUFFIXES = ("/feed", "/feed/", "/rss", "/rss.xml", "/feed.xml", "/atom.xml")
# Feed paths published by a CMS, keyed by the platform detected from the page.
FEED_DISCOVERY_PLATFORM_SUFFIXES: dict[str, tuple[str, ...]] = {
    "wordpress": ("/feed/", "?feed=rss2"),
    "ghost": ("/rss/", "/rss"),
    "blogger": ("/feeds/posts/default",),
    "substack": ("/feed",),
    "medium": ("/feed",),
    "squarespace": ("/blog?format=rss",),
}
# Third-party feed hosts that publish a site's feed under the site's own slug.
FEED_DISCOVERY_THIRD_PARTY_URLS = (
    "https://feeds.feedburner.com/{host}",
    "https://feedpress.me/{host}",
)
# Upper bounds that keep one lookup from turning into a crawl.
FEED_DISCOVERY_MAX_PARENT_PAGES = 3
FEED_DISCOVERY_MAX_LINK_CANDIDATES = 10
FEED_DISCOVERY_MAX_SITEMAP_CANDIDATES = 5
FEED_DISCOVERY_MAX_BLOG_SECTIONS = 3
FEED_DISCOVERY_MAX_RESULTS = 5
FEED_DISCOVERY_CONCURRENCY = 8
FEED_DISCOVERY_PROBE_TIMEOUT_SECONDS = 6
FEED_DISCOVERY_BUDGET_SECONDS = 12.0
FEED_DISCOVERY_MAX_PAGE_BYTES = 3 * 1024 * 1024  # Bounded HTML download per page

# Catalog verification polling + circuit breakers
CATALOG_VERIFY_INTERVAL_MINUTES = 120  # Healthy candidate re-check cadence
CATALOG_VERIFY_BACKOFF_MINUTES = 30  # Base for exponential backoff after a fetch error
CATALOG_MAX_FAILURES = 5  # Consecutive failures before a feed is QUARANTINED
CATALOG_QUARANTINE_RECHECK_HOURS = 24 * 7  # Quarantined feeds are retried this rarely
CATALOG_VERIFY_BATCH_SIZE = 100  # Feeds dispatched per scheduling pass

# Synthetic newsroom feeds
CATALOG_SYNTHETIC_FEED_PATH = "/api/catalog/synthetic/{feed_id}.atom"
CATALOG_SYNTHETIC_CACHE_TTL_SECONDS = 1800  # Served Atom is cached briefly to avoid re-scraping
CATALOG_SYNTHETIC_MIN_ITEMS = 3  # Below this the DOM parse is treated as failed (browser fallback)
CATALOG_SYNTHETIC_MAX_ITEMS = 50  # Cap entries per generated feed

# Catalog connectors (app/services/catalog/connectors/)
CATALOG_CONNECTOR_TIMEOUT = 30  # Seconds per connector HTTP request
SEC_COMPANY_TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
SEC_ATOM_URL_TEMPLATE = (
    "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type={filing_type}&count=40&output=atom"
)
FEDERAL_REGISTER_AGENCIES_URL = "https://www.federalregister.gov/api/v1/agencies.json"
WIKIDATA_SPARQL_ENDPOINT = "https://query.wikidata.org/sparql"

# Database Pagination
MAX_PAGE_SIZE = 100  # Maximum items to return in a single page for list endpoints
# The catalog browse returns every source in one response (the UI has no pagination), so it needs
# a larger cap than the default list endpoints.
CATALOG_SOURCES_MAX_LIMIT = 1000
MAX_FEEDS_BATCH_SIZE = 1000  # Maximum feeds to process in a single batch
ARTICLE_INGEST_BATCH_SIZE = 100  # Rows per bulk insert when ingesting parsed feed articles
# A dispatched refresh leases its feed by pushing next_fetch_at this far out. The lease is
# replaced by the adaptive interval when the fetch completes; it only expires on its own if
# a task is lost, which is what keeps a feed from being dispatched twice.
FEED_REFRESH_LEASE_MINUTES = 15
# Hard cap on the Redis task stream. Completed entries are never removed otherwise, so an
# unbounded stream grows until the broker runs out of memory.
TASK_STREAM_MAXLEN = 50_000
MAX_FOLLOW_CHECK_ITEMS = 20  # Maximum feed URLs / IDs accepted by the follow-status check

# String Length Limits
MAX_URL_LENGTH = 2048
MAX_TITLE_LENGTH = 500
MAX_DESCRIPTION_LENGTH = 2000
CLIPPED_EXCERPT_MAX_LENGTH = 280  # Fallback description length when a clip has no SEO description
CLIPPED_EXCERPT_MIN_LENGTH = 80  # Keep adding leading sentences until the fallback excerpt is this long
MAX_FOLDER_NAME_LENGTH = 255
MAX_TAG_NAME_LENGTH = 50

# Cache Keys
USER_CACHE_PREFIX = "user:"
ARTICLE_CACHE_PREFIX = "article:"

# Cache TTL (Time To Live) in seconds
ARTICLE_LIST_CACHE_TTL = 300  # 5 minutes for article lists
AI_CACHE_TTL = 86400  # 24 hours for AI results
OPML_TASK_CACHE_TTL = 86400  # 24 hours for OPML import tasks

# User Agent — realistic modern Chrome UA to avoid 403 blocks from bot detection
BROWSER_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
)

# HTTP Client Configuration
HTTP_CLIENT_POOL_LIMITS = 200  # Maximum number of connections to pool
HTTP_CLIENT_MAX_KEEPALIVE = 20  # Maximum number of keep-alive connections
HTTP_CLIENT_KEEPALIVE_EXPIRY = 30.0  # Seconds before an idle connection is closed

# Article Priorities
ARTICLE_PRIORITIES = ["low", "medium", "high"]

# Time Deltas
RECENT_READ_CUTOFF = timedelta(days=30)
OLD_ARTICLE_CUTOFF = timedelta(days=90)

# Date Validation
MIN_VALID_PUBLISHED_YEAR = 1990  # Minimum year for valid article publication dates

# Unread Article Management
UNREAD_RETENTION_DAYS = 30  # Auto-mark articles older than this as read
INITIAL_UNREAD_COUNT = 10  # Number of recent articles to show as unread on new subscriptions

# Newsletters arrive by email into virtual feeds; their feed URL and article links use this scheme
NEWSLETTER_URL_SCHEME = "newsletter://"
NEWSLETTER_LIMIT_ERROR_CODE = "NEWSLETTER_LIMIT_EXCEEDED"
NEWSLETTER_PLAN_REQUIRED_ERROR_CODE = "NEWSLETTER_PLAN_REQUIRED"  # Recipient's plan excludes newsletters

# Plan Downgrade Compliance
# A user whose current holdings exceed their role's limits (e.g. Pro -> Basic with 200 feeds)
# must pick what to keep before content endpoints serve them again.
DOWNGRADE_ACTION_REQUIRED_ERROR_CODE = "DOWNGRADE_ACTION_REQUIRED"
PLAN_COMPLIANCE_CACHE_KEY_PREFIX = "plan_compliant"  # plan_compliant:{user_id}
PLAN_COMPLIANCE_CACHE_TTL_SECONDS = 60  # Only a compliant result is cached

# Article Compaction (Cleanup)
ARTICLE_RETENTION_DAYS = 7  # Delete articles older than 30 days (beyond minimum retention)
MIN_ARTICLES_PER_FEED = 50  # Keep at least 50 newest articles per feed

# Content Extraction
# Visible-text length at or above which feed-supplied content is treated as the full article.
# Deliberately well above a typical truncated teaser ("two sentences + Read more", ~200-600
# chars): anything shorter is a candidate for full-text extraction from the source URL.
MIN_CONTENT_LENGTH = 1500  # Minimum visible-text length to consider content complete
AUTO_EXTRACT_ON_FETCH = True  # Extract content automatically when fetching articles. TODO: This should be user-specific
CONTENT_EXTRACTION_TIMEOUT = 5  # seconds - timeout for fetching and extracting content
CONTENT_EXTRACTION_MAX_CONCURRENCY = 4  # Concurrent page extractions per process
MAX_EXTRACTED_PAGE_SIZE_BYTES = 5 * 1024 * 1024  # 5MB cap for article HTML downloads
# Extracted text must beat the feed's own content by this factor to be worth storing; a scrape
# that returns no more than the feed already gave us is noise (paywall stub, cookie wall).
EXTRACTION_MIN_GAIN_RATIO = 1.2
FAVICON_FETCH_TIMEOUT = 10  # seconds - timeout for fetching canonical URL and favicon

# Daily Usage Counters (Redis)
USAGE_COUNTER_TTL_SECONDS = 36 * 3600  # 36h - safe across timezone day boundaries
SCRAPE_USAGE_KEY_PREFIX = "scrape_usage"  # scrape_usage:{user_id}:{YYYY-MM-DD}

# AI Service
DEFAULT_AI_MAX_TOKENS = 1000  # Default maximum tokens for AI responses
MAX_COMPOSITE_TEXT_LENGTH = 1000  # Maximum length for composite text in AI processing
MAX_AI_SUMMARIZATION_CONTENT_BYTES = 100 * 1024  # Maximum content size for summarization (100KB)
MAX_AI_TRANSLATION_CONTENT_BYTES = 50 * 1024  # Maximum content size for translation (50KB)
MAX_AI_HIGHLIGHT_CONTENT_BYTES = 50 * 1024  # Maximum content size for AI highlights (50KB)
MAX_AI_INPUT_CHARS = 15000  # Maximum characters for AI input

# Article Summarization ("The Gist")
SUMMARY_TEMPERATURE = 0.2  # Lower than the generic default; extraction wants determinism
SUMMARY_MAX_OUTPUT_TOKENS = 4000  # Headroom for long features / CJK; not the bottleneck

# Layman Summaries (primary-source plain-language translation)
LAYMAN_SUMMARY_MAX_INPUT_TOKENS = 3000  # Hard prompt ceiling for dense primary-source documents
LAYMAN_SUMMARY_MAX_OUTPUT_TOKENS = 800  # JSON with a headline, a few bullets and an impact note
LAYMAN_SUMMARY_TEMPERATURE = 0.2  # Accurate translation, not creative writing
LAYMAN_SUMMARY_CHARS_PER_TOKEN = 4  # Rough English approximation used for truncation


# Codex Digest
CODEX_INGEST_WINDOW_HOURS = 24  # Fixed lookback window for v1
# Phase 1 catalog cap, applied after folder exclusions, per-feed capping, and title dedupe.
CODEX_MAX_ARTICLES = 1000
CODEX_MAX_PER_FEED = 30  # Stops one hyperactive feed dominating the catalog
CODEX_MAX_DEVELOPMENTS = 5  # Clusters synthesised and shown; the model may find more
# Bodies fetched per cluster for Phase 2. Raised above the display cap's floor so the model
# judges "best write-up" from full text for as many candidates as will actually be cited.
CODEX_MAX_ARTICLES_PER_DEVELOPMENT_FULLTEXT = 5
CODEX_MAX_ARTICLES_PER_DEVELOPMENT_DISPLAY = 8  # Article refs shown under a Development card
CODEX_MAX_WORTH_READING = 4  # Standalone strip size
CODEX_MAX_WORTH_READING_FALLBACK = 6  # Raised cap when Phase 1 finds no valid clusters
CODEX_FULLTEXT_CHAR_CAP = 12000  # Per-article body truncation for Phase 2
CODEX_FULLTEXT_FETCH_CONCURRENCY = 6  # asyncio.Semaphore bound on Phase 1.5
CODEX_SNIPPET_CHAR_CAP = 280  # Phase 1 snippet length
CODEX_GATHER_PAGE_SIZE = 100  # Page size for the Phase 0 get_articles pagination loop
# "Reading time reclaimed" stat — the source articles Codex folds into Developments would have
# taken this long to read; the digest takes ~2 minutes. Only Development write-ups count
# (Worth Reading is still meant to be read). Full text gives a real word count; the rest fall
# back to CODEX_ASSUMED_WORDS_PER_ARTICLE.
CODEX_READING_WPM = 220  # Adult non-fiction silent reading speed (200-250 band)
CODEX_ASSUMED_WORDS_PER_ARTICLE = 650  # Fallback when a cited article had no full text fetched
CODEX_MAX_MINUTES_CONDENSED = 90  # Clamp — above this the stat reads as "~90+ min"
CODEX_MAX_DAY_THEMES = 4  # Phase 1 "today's keywords" tag count

# A generation task times out at 300s server-side (Taskiq `timeout=300`, `max_retries=1` on
# generate_codex_digest_task). A PENDING/IN_PROGRESS row still around well past that is
# orphaned - the worker crashed, was killed mid-task (e.g. a dev restart), or hit an uncaught
# cancellation that skipped the pipeline's own FAILED-marking. Self-heal it to FAILED rather
# than polling it (and blocking the quota) forever.
CODEX_STALE_IN_FLIGHT_MINUTES = 12

# Development card imagery. The pipeline probes each cited article's image and picks a hero +
# a small strip, so the client renders exactly what it's told (no client-side measuring).
CODEX_HERO_MIN_WIDTH = 1000  # A hero band spans the card's main column — below this it upscales
CODEX_HERO_MIN_RATIO = 1.2  # width/height floor — reject near-square / portrait crops for a hero
CODEX_STRIP_MIN_WIDTH = 400  # Below this an image can't even fill a strip/mosaic tile cleanly
CODEX_MAX_STRIP_IMAGES = 4  # Strip tops out at a 2x2 mosaic
# Only the first N candidate images can end up rendered (1 hero + the strip cap), so probing
# past that is wasted work — cap the fan-out there.
CODEX_MAX_IMAGE_PROBES = CODEX_MAX_STRIP_IMAGES + 1
CODEX_IMAGE_PROBE_BYTES = 65536  # Ranged GET size — enough for the header of any common format
CODEX_IMAGE_PROBE_TIMEOUT = 4.0  # Per-image probe timeout (seconds)
CODEX_IMAGE_PROBE_CONCURRENCY = 8  # asyncio.Semaphore bound on the probe fan-out

# AI Highlights (Skim Mode)
HIGHLIGHT_TEXT_INTEGRITY_MIN_SIMILARITY = 0.85  # Min word-level similarity to accept AI highlight output


# Common Error Messages
ERROR_FEED_NOT_FOUND = "Feed not found"
ERROR_ARTICLE_NOT_FOUND = "Article not found"
ERROR_HIGHLIGHT_NOT_FOUND = "Highlight not found"
ERROR_FOLDER_NOT_FOUND = "Folder not found"
ERROR_USER_NOT_FOUND = "User profile not found"
ERROR_INVALID_FOLDER_DATA = "Invalid folder data"

# Response Compression Configuration
COMPRESSION_MIN_SIZE = 500  # Minimum response size in bytes to compress
COMPRESSION_LEVEL = 5  # Brotli compression level (0-11, higher = better compression but slower)
COMPRESSION_CONTENT_TYPES = {
    "application/json",
    "application/javascript",
    "text/html",
    "text/css",
    "text/plain",
    "text/xml",
    "application/xml",
}

# Cursor Pagination Configuration
DEFAULT_CURSOR_LIMIT = 50  # Default number of items per cursor page
MAX_CURSOR_LIMIT = 200  # Maximum items allowed per cursor page


# HTML Sanitization
ALLOWED_TAGS = {
    "a",
    "abbr",
    "acronym",
    "b",
    "blockquote",
    "br",
    "code",
    "div",
    "em",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "hr",
    "i",
    "img",
    "li",
    "ol",
    "p",
    "pre",
    "span",
    "strong",
    "table",
    "tbody",
    "td",
    "th",
    "thead",
    "tr",
    "ul",
    "video",
    "source",
    "figure",
    "figcaption",
}

ALLOWED_ATTRIBUTES = {
    "a": {"href", "title", "target"},
    "img": {"src", "alt", "title", "width", "height"},
    "video": {"src", "controls", "poster"},
    "source": {"src", "type"},
    "code": {"class"},
    "span": {"class"},
    "div": {"class"},
}

# --- SSRF protection (app/utils/security.py) ---
SSRF_ALLOWED_SCHEMES = {"http", "https", "rsshub"}
BLOCKED_HOSTNAMES = {"localhost", "0.0.0.0", "metadata.google.internal"}  # noqa: S104
# Ranges not flagged by ipaddress' is_private/is_reserved that must still be blocked
BLOCKED_IP_NETWORKS = (
    ipaddress.ip_network("100.64.0.0/10"),  # carrier-grade NAT
    ipaddress.ip_network("169.254.0.0/16"),  # link-local / cloud metadata
    ipaddress.ip_network("fd00:ec2::/32"),  # AWS IPv6 metadata
)
