"""
GitLab REST API v4 Client
Handles pagination, rate limiting, and error handling.
"""
import time
import requests
from typing import Generator, Any
from tqdm import tqdm

from ..config import PER_PAGE, RATE_LIMIT_DELAY, RuntimeConfig


class GitLabAPIClient:
    """Client for GitLab REST API v4 with pagination and rate limiting."""
    
    def __init__(self, config: RuntimeConfig):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update(config.headers)
        self._request_count = 0
    
    def _request(
        self,
        endpoint: str,
        params: dict = None,
        retries: int = 3
    ) -> requests.Response:
        """Make a rate-limited request with retry logic."""
        url = f"{self.config.api_url}{endpoint}"
        params = params or {}
        
        for attempt in range(retries):
            try:
                # Rate limiting
                if self._request_count > 0:
                    time.sleep(RATE_LIMIT_DELAY)
                
                response = self.session.get(url, params=params, timeout=30)
                self._request_count += 1
                
                # Handle rate limit (429)
                if response.status_code == 429:
                    retry_after = int(response.headers.get("Retry-After", 60))
                    print(f"⏳ Rate limited. Waiting {retry_after}s...")
                    time.sleep(retry_after)
                    continue
                
                response.raise_for_status()
                return response
                
            except requests.exceptions.RequestException as e:
                if attempt == retries - 1:
                    raise
                wait_time = 2 ** attempt
                print(f"⚠️ Request failed, retrying in {wait_time}s: {e}")
                time.sleep(wait_time)
        
        raise Exception(f"Failed after {retries} retries")
    
    def get(self, endpoint: str, params: dict = None) -> Any:
        """Get a single resource."""
        response = self._request(endpoint, params)
        return response.json()
    
    def get_paginated(
        self,
        endpoint: str,
        params: dict = None,
        desc: str = None
    ) -> Generator[Any, None, None]:
        """
        Get all pages of a resource using keyset pagination.
        Yields items one by one.
        """
        params = params or {}
        params["per_page"] = PER_PAGE
        page = 1
        
        with tqdm(desc=desc, unit=" items") as pbar:
            while True:
                params["page"] = page
                response = self._request(endpoint, params)
                items = response.json()
                
                if not items:
                    break
                
                for item in items:
                    yield item
                    pbar.update(1)
                
                # Check if there are more pages
                if len(items) < PER_PAGE:
                    break
                
                page += 1
    
    def get_all(
        self,
        endpoint: str,
        params: dict = None,
        desc: str = None
    ) -> list[Any]:
        """Get all items from a paginated endpoint as a list."""
        return list(self.get_paginated(endpoint, params, desc))
    
    # === Specific Endpoints ===
    
    def get_current_user(self) -> dict:
        """Get the authenticated user's profile."""
        return self.get("/user")
    
    def get_users(self) -> list[dict]:
        """Get all users (requires admin for full list)."""
        return self.get_all("/users", desc="👥 Fetching users")
    
    def get_projects(self, membership: bool = False) -> list[dict]:
        """
        Get projects.
        - membership=True: Only projects user is member of (for personal mode)
        - membership=False: All visible projects (for team mode)
        """
        params = {
            "archived": "false",
            "simple": "true",
            "membership": str(membership).lower()
        }
        return self.get_all("/projects", params, desc="📁 Fetching projects")
    
    def get_project_commits(
        self,
        project_id: int,
        since: str,
        until: str,
        author_email: str = None
    ) -> list[dict]:
        """Get commits for a project within date range."""
        params = {
            "since": since,
            "until": until,
            "with_stats": "true"
        }
        if author_email:
            params["author"] = author_email
        
        try:
            return self.get_all(
                f"/projects/{project_id}/repository/commits",
                params
            )
        except requests.exceptions.HTTPError as e:
            # Project might not have repository or access denied
            if e.response.status_code in [403, 404]:
                return []
            raise
    
    def get_project_merge_requests(
        self,
        project_id: int,
        since: str,
        until: str,
        author_id: int = None
    ) -> list[dict]:
        """Get merge requests for a project within date range."""
        params = {
            "created_after": since,
            "created_before": until,
            "state": "all"
        }
        if author_id:
            params["author_id"] = author_id
        
        try:
            return self.get_all(f"/projects/{project_id}/merge_requests", params)
        except requests.exceptions.HTTPError as e:
            if e.response.status_code in [403, 404]:
                return []
            raise
    
    def get_project_issues(
        self,
        project_id: int,
        since: str,
        until: str,
        author_id: int = None
    ) -> list[dict]:
        """Get issues for a project within date range."""
        params = {
            "created_after": since,
            "created_before": until,
            "state": "all"
        }
        if author_id:
            params["author_id"] = author_id
        
        try:
            return self.get_all(f"/projects/{project_id}/issues", params)
        except requests.exceptions.HTTPError as e:
            if e.response.status_code in [403, 404]:
                return []
            raise
    
    def get_project_pipelines(
        self,
        project_id: int,
        since: str,
        until: str
    ) -> list[dict]:
        """Get pipelines for a project within date range."""
        params = {
            "updated_after": since,
            "updated_before": until
        }
        
        try:
            return self.get_all(f"/projects/{project_id}/pipelines", params)
        except requests.exceptions.HTTPError as e:
            if e.response.status_code in [403, 404]:
                return []
            raise
