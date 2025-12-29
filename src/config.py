"""
GitLab Wrapped - Configuration Module
Supports both Personal and Team modes.
"""
import os
import hashlib
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
METRICS_DIR = DATA_DIR / "metrics"

# Ensure directories exist
for dir_path in [RAW_DIR, PROCESSED_DIR, METRICS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# GitLab Configuration (from environment or runtime)
GITLAB_URL = os.getenv("GITLAB_URL", "")
GITLAB_TOKEN = os.getenv("GITLAB_TOKEN", "")
RECAP_YEAR = int(os.getenv("RECAP_YEAR", "2025"))

# Mode: "personal" or "team"
MODE = os.getenv("MODE", "personal")

# API Configuration
API_VERSION = "v4"
PER_PAGE = 100
RATE_LIMIT_DELAY = 0.1  # seconds between requests

# Bot patterns to exclude
BOT_PATTERNS = ["bot", "ci", "automation", "dependabot", "renovate"]


def get_api_url(gitlab_url: str = None) -> str:
    """Get the full API URL for GitLab."""
    url = gitlab_url or GITLAB_URL
    return f"{url.rstrip('/')}/api/{API_VERSION}"


def generate_alias(user_id: int | str) -> str:
    """
    Generate an anonymous alias from user_id.
    Uses SHA256 hash with 'dev-' prefix.
    Example: dev-a3f9
    """
    hash_input = str(user_id).encode('utf-8')
    hash_digest = hashlib.sha256(hash_input).hexdigest()
    return f"dev-{hash_digest[:4]}"


def is_bot_user(username: str) -> bool:
    """Check if a username belongs to a bot."""
    username_lower = username.lower()
    return any(pattern in username_lower for pattern in BOT_PATTERNS)


def get_year_range(year: int = None) -> tuple[str, str]:
    """Get ISO date range for the specified year."""
    y = year or RECAP_YEAR
    return f"{y}-01-01T00:00:00Z", f"{y}-12-31T23:59:59Z"


class RuntimeConfig:
    """Runtime configuration that can be set dynamically."""
    
    def __init__(
        self,
        gitlab_url: str,
        gitlab_token: str,
        year: int = 2025,
        mode: str = "personal"
    ):
        self.gitlab_url = gitlab_url.rstrip('/')
        self.gitlab_token = gitlab_token
        self.year = year
        self.mode = mode
        self.api_url = f"{self.gitlab_url}/api/{API_VERSION}"
        self.since, self.until = get_year_range(year)
    
    @property
    def headers(self) -> dict:
        """Get API request headers."""
        return {"PRIVATE-TOKEN": self.gitlab_token}
