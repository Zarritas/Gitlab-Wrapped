"""
Data Normalizer
Unifies author identities, applies aliases, normalizes dates.
"""
import json
from pathlib import Path
from datetime import datetime
from dateutil import parser as dateparser
from typing import Any

from ..config import RAW_DIR, PROCESSED_DIR, generate_alias, is_bot_user


class DataNormalizer:
    """Normalizes extracted GitLab data."""
    
    def __init__(self, mode: str = "personal"):
        self.mode = mode
        self.raw_dir = RAW_DIR
        self.output_dir = PROCESSED_DIR
        
        # Author mapping: email/username -> unified author info
        self.author_map: dict[str, dict] = {}
        self.exclusion_log: list[dict] = []
    
    def load_json(self, filename: str) -> Any:
        """Load JSON file from raw directory."""
        filepath = self.raw_dir / filename
        if not filepath.exists():
            return []
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def save_json(self, filename: str, data: Any) -> Path:
        """Save data as JSON file to processed directory."""
        filepath = self.output_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)
        return filepath
    
    def normalize_datetime(self, dt_string: str) -> str:
        """Normalize datetime string to UTC ISO format."""
        if not dt_string:
            return None
        try:
            dt = dateparser.parse(dt_string)
            return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        except Exception:
            return dt_string
    
    def get_author_key(self, author_info: dict) -> str:
        """Get a unique key for an author."""
        # Priority: user_id > email > username
        if author_info.get("id"):
            return f"id:{author_info['id']}"
        if author_info.get("email"):
            return f"email:{author_info['email'].lower()}"
        if author_info.get("username"):
            return f"username:{author_info['username'].lower()}"
        if author_info.get("author_email"):
            return f"email:{author_info['author_email'].lower()}"
        if author_info.get("author_name"):
            return f"name:{author_info['author_name'].lower()}"
        return "unknown"
    
    def register_author(self, author_info: dict) -> dict:
        """Register and return normalized author info with alias."""
        key = self.get_author_key(author_info)
        
        if key in self.author_map:
            return self.author_map[key]
        
        # Extract user_id for alias generation
        user_id = author_info.get("id") or author_info.get("author_id")
        if not user_id:
            # Generate from email hash if no user_id
            email = author_info.get("email") or author_info.get("author_email", "")
            user_id = hash(email.lower()) & 0xFFFFFFFF
        
        alias = generate_alias(user_id)
        
        normalized = {
            "alias": alias,
            "user_id": author_info.get("id"),
            # Don't store real names/emails in team mode
            "username": author_info.get("username") if self.mode == "personal" else None,
        }
        
        self.author_map[key] = normalized
        return normalized
    
    def normalize_commit(self, commit: dict) -> dict:
        """Normalize a commit record."""
        author_info = {
            "author_email": commit.get("author_email"),
            "author_name": commit.get("author_name"),
        }
        author = self.register_author(author_info)
        
        stats = commit.get("stats", {})
        
        return {
            "id": commit.get("id"),
            "short_id": commit.get("short_id"),
            "title": commit.get("title"),
            "created_at": self.normalize_datetime(commit.get("created_at")),
            "author_alias": author["alias"],
            "project_id": commit.get("_project_id"),
            "project_name": commit.get("_project_name"),
            "additions": stats.get("additions", 0),
            "deletions": stats.get("deletions", 0),
            "total": stats.get("total", 0),
        }
    
    def normalize_merge_request(self, mr: dict) -> dict:
        """Normalize a merge request record."""
        author = mr.get("author", {})
        author_normalized = self.register_author(author)
        
        merged_by = mr.get("merged_by", {})
        merged_by_normalized = self.register_author(merged_by) if merged_by else None
        
        return {
            "id": mr.get("id"),
            "iid": mr.get("iid"),
            "title": mr.get("title"),
            "state": mr.get("state"),
            "created_at": self.normalize_datetime(mr.get("created_at")),
            "merged_at": self.normalize_datetime(mr.get("merged_at")),
            "closed_at": self.normalize_datetime(mr.get("closed_at")),
            "author_alias": author_normalized["alias"],
            "merged_by_alias": merged_by_normalized["alias"] if merged_by_normalized else None,
            "project_id": mr.get("_project_id"),
            "project_name": mr.get("_project_name"),
            "source_branch": mr.get("source_branch"),
            "target_branch": mr.get("target_branch"),
        }
    
    def normalize_issue(self, issue: dict) -> dict:
        """Normalize an issue record."""
        author = issue.get("author", {})
        author_normalized = self.register_author(author)
        
        closed_by = issue.get("closed_by", {})
        closed_by_normalized = self.register_author(closed_by) if closed_by else None
        
        return {
            "id": issue.get("id"),
            "iid": issue.get("iid"),
            "title": issue.get("title"),
            "state": issue.get("state"),
            "created_at": self.normalize_datetime(issue.get("created_at")),
            "closed_at": self.normalize_datetime(issue.get("closed_at")),
            "author_alias": author_normalized["alias"],
            "closed_by_alias": closed_by_normalized["alias"] if closed_by_normalized else None,
            "project_id": issue.get("_project_id"),
            "project_name": issue.get("_project_name"),
            "labels": issue.get("labels", []),
        }
    
    def normalize_pipeline(self, pipeline: dict) -> dict:
        """Normalize a pipeline record."""
        return {
            "id": pipeline.get("id"),
            "status": pipeline.get("status"),
            "ref": pipeline.get("ref"),
            "created_at": self.normalize_datetime(pipeline.get("created_at")),
            "updated_at": self.normalize_datetime(pipeline.get("updated_at")),
            "project_id": pipeline.get("_project_id"),
            "project_name": pipeline.get("_project_name"),
            "duration": pipeline.get("duration"),
        }
    
    def normalize_project(self, project: dict) -> dict:
        """Normalize a project record."""
        return {
            "id": project.get("id"),
            "name": project.get("name"),
            "path": project.get("path"),
            "path_with_namespace": project.get("path_with_namespace"),
            "visibility": project.get("visibility"),
            "created_at": self.normalize_datetime(project.get("created_at")),
        }
    
    def run(self) -> dict:
        """Run the normalization process."""
        print("🔄 Starting Data Normalization")
        print(f"   Mode: {self.mode}")
        print()
        
        # Load raw data
        print("📥 Loading raw data...")
        commits_raw = self.load_json("commits.json")
        mrs_raw = self.load_json("merge_requests.json")
        issues_raw = self.load_json("issues.json")
        pipelines_raw = self.load_json("pipelines.json")
        projects_raw = self.load_json("projects.json")
        
        # Normalize each dataset
        print("🔧 Normalizing commits...")
        commits = [self.normalize_commit(c) for c in commits_raw]
        
        print("🔧 Normalizing merge requests...")
        merge_requests = [self.normalize_merge_request(mr) for mr in mrs_raw]
        
        print("🔧 Normalizing issues...")
        issues = [self.normalize_issue(i) for i in issues_raw]
        
        print("🔧 Normalizing pipelines...")
        pipelines = [self.normalize_pipeline(p) for p in pipelines_raw]
        
        print("🔧 Normalizing projects...")
        projects = [self.normalize_project(p) for p in projects_raw]
        
        # Remove duplicates
        print("🔍 Removing duplicates...")
        commits = self._deduplicate(commits, "id")
        merge_requests = self._deduplicate(merge_requests, "id")
        issues = self._deduplicate(issues, "id")
        pipelines = self._deduplicate(pipelines, "id")
        
        # Save processed data
        print("\n💾 Saving processed data...")
        self.save_json("commits.json", commits)
        self.save_json("merge_requests.json", merge_requests)
        self.save_json("issues.json", issues)
        self.save_json("pipelines.json", pipelines)
        self.save_json("projects.json", projects)
        
        # Save author map (without sensitive info in team mode)
        author_aliases = {k: v["alias"] for k, v in self.author_map.items()}
        self.save_json("author_aliases.json", author_aliases)
        
        # Save exclusion log
        self.save_json("exclusion_log.json", self.exclusion_log)
        
        summary = {
            "normalized_at": datetime.utcnow().isoformat(),
            "counts": {
                "commits": len(commits),
                "merge_requests": len(merge_requests),
                "issues": len(issues),
                "pipelines": len(pipelines),
                "projects": len(projects),
                "unique_authors": len(self.author_map),
            },
            "exclusions": len(self.exclusion_log)
        }
        self.save_json("normalization_summary.json", summary)
        
        print("\n✅ Normalization complete!")
        print(f"   📝 Commits: {len(commits)}")
        print(f"   🔀 Merge Requests: {len(merge_requests)}")
        print(f"   🐛 Issues: {len(issues)}")
        print(f"   🚀 Pipelines: {len(pipelines)}")
        print(f"   👥 Unique Authors: {len(self.author_map)}")
        
        return summary
    
    def _deduplicate(self, items: list[dict], key: str) -> list[dict]:
        """Remove duplicate items based on a key."""
        seen = set()
        unique = []
        for item in items:
            item_key = item.get(key)
            if item_key and item_key not in seen:
                seen.add(item_key)
                unique.append(item)
        return unique
