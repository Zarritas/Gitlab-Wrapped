"""
GitLab Data Extraction Orchestrator
Extracts all necessary data for GitLab Wrapped.
"""
import json
import sys
from pathlib import Path
from datetime import datetime
from tqdm import tqdm

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.config import RuntimeConfig, RAW_DIR, is_bot_user
from src.extract.api_client import GitLabAPIClient


class DataExtractor:
    """Orchestrates data extraction from GitLab."""
    
    def __init__(self, config: RuntimeConfig):
        self.config = config
        self.client = GitLabAPIClient(config)
        self.current_user = None
        self.output_dir = RAW_DIR
    
    def save_json(self, filename: str, data: any) -> Path:
        """Save data as JSON file."""
        filepath = self.output_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)
        return filepath
    
    def extract_personal(self) -> dict:
        """
        Extract data for personal mode.
        Only fetches data for the authenticated user.
        """
        print("🔐 Starting Personal Mode Extraction")
        print(f"📅 Year: {self.config.year}")
        print(f"🌐 GitLab: {self.config.gitlab_url}")
        print()
        
        # Get current user
        print("👤 Fetching your profile...")
        self.current_user = self.client.get_current_user()
        user_id = self.current_user["id"]
        user_email = self.current_user.get("email", "")
        username = self.current_user["username"]
        
        print(f"   ✓ Logged in as: {username}")
        self.save_json("current_user.json", self.current_user)
        
        # Get projects user is member of
        print("\n📁 Fetching your projects...")
        projects = self.client.get_projects(membership=True)
        print(f"   ✓ Found {len(projects)} projects")
        self.save_json("projects.json", projects)
        
        # Extract data from each project
        all_commits = []
        all_merge_requests = []
        all_issues = []
        all_pipelines = []
        
        print(f"\n📊 Extracting data from {len(projects)} projects...")
        for project in tqdm(projects, desc="🔄 Processing projects"):
            project_id = project["id"]
            project_name = project["path_with_namespace"]
            
            # Commits (filtered by author email)
            commits = self.client.get_project_commits(
                project_id,
                self.config.since,
                self.config.until,
                author_email=user_email
            )
            for commit in commits:
                commit["_project_id"] = project_id
                commit["_project_name"] = project_name
            all_commits.extend(commits)
            
            # Merge Requests (filtered by author)
            mrs = self.client.get_project_merge_requests(
                project_id,
                self.config.since,
                self.config.until,
                author_id=user_id
            )
            for mr in mrs:
                mr["_project_id"] = project_id
                mr["_project_name"] = project_name
            all_merge_requests.extend(mrs)
            
            # Issues (filtered by author)
            issues = self.client.get_project_issues(
                project_id,
                self.config.since,
                self.config.until,
                author_id=user_id
            )
            for issue in issues:
                issue["_project_id"] = project_id
                issue["_project_name"] = project_name
            all_issues.extend(issues)
            
            # Pipelines (all, we'll filter by user in transform)
            pipelines = self.client.get_project_pipelines(
                project_id,
                self.config.since,
                self.config.until
            )
            for pipeline in pipelines:
                pipeline["_project_id"] = project_id
                pipeline["_project_name"] = project_name
            all_pipelines.extend(pipelines)
        
        # Save all data
        print("\n💾 Saving extracted data...")
        self.save_json("commits.json", all_commits)
        self.save_json("merge_requests.json", all_merge_requests)
        self.save_json("issues.json", all_issues)
        self.save_json("pipelines.json", all_pipelines)
        
        summary = {
            "mode": "personal",
            "user": username,
            "year": self.config.year,
            "extracted_at": datetime.utcnow().isoformat(),
            "counts": {
                "projects": len(projects),
                "commits": len(all_commits),
                "merge_requests": len(all_merge_requests),
                "issues": len(all_issues),
                "pipelines": len(all_pipelines)
            }
        }
        self.save_json("extraction_summary.json", summary)
        
        print("\n✅ Extraction complete!")
        print(f"   📁 Projects: {len(projects)}")
        print(f"   📝 Commits: {len(all_commits)}")
        print(f"   🔀 Merge Requests: {len(all_merge_requests)}")
        print(f"   🐛 Issues: {len(all_issues)}")
        print(f"   🚀 Pipelines: {len(all_pipelines)}")
        
        return summary
    
    def extract_team(self) -> dict:
        """
        Extract data for team mode.
        Fetches data for all users and projects.
        """
        print("👥 Starting Team Mode Extraction")
        print(f"📅 Year: {self.config.year}")
        print(f"🌐 GitLab: {self.config.gitlab_url}")
        print()
        
        # Get all users (excluding bots)
        print("👥 Fetching users...")
        all_users = self.client.get_users()
        users = [u for u in all_users if not is_bot_user(u.get("username", ""))]
        print(f"   ✓ Found {len(users)} users (excluded {len(all_users) - len(users)} bots)")
        self.save_json("users.json", users)
        
        # Get all projects
        print("\n📁 Fetching all projects...")
        projects = self.client.get_projects(membership=False)
        print(f"   ✓ Found {len(projects)} projects")
        self.save_json("projects.json", projects)
        
        # Extract data from each project
        all_commits = []
        all_merge_requests = []
        all_issues = []
        all_pipelines = []
        
        print(f"\n📊 Extracting data from {len(projects)} projects...")
        for project in tqdm(projects, desc="🔄 Processing projects"):
            project_id = project["id"]
            project_name = project["path_with_namespace"]
            
            # Commits (all authors)
            commits = self.client.get_project_commits(
                project_id,
                self.config.since,
                self.config.until
            )
            for commit in commits:
                commit["_project_id"] = project_id
                commit["_project_name"] = project_name
            all_commits.extend(commits)
            
            # Merge Requests (all authors)
            mrs = self.client.get_project_merge_requests(
                project_id,
                self.config.since,
                self.config.until
            )
            for mr in mrs:
                mr["_project_id"] = project_id
                mr["_project_name"] = project_name
            all_merge_requests.extend(mrs)
            
            # Issues (all authors)
            issues = self.client.get_project_issues(
                project_id,
                self.config.since,
                self.config.until
            )
            for issue in issues:
                issue["_project_id"] = project_id
                issue["_project_name"] = project_name
            all_issues.extend(issues)
            
            # Pipelines
            pipelines = self.client.get_project_pipelines(
                project_id,
                self.config.since,
                self.config.until
            )
            for pipeline in pipelines:
                pipeline["_project_id"] = project_id
                pipeline["_project_name"] = project_name
            all_pipelines.extend(pipelines)
        
        # Save all data
        print("\n💾 Saving extracted data...")
        self.save_json("commits.json", all_commits)
        self.save_json("merge_requests.json", all_merge_requests)
        self.save_json("issues.json", all_issues)
        self.save_json("pipelines.json", all_pipelines)
        
        summary = {
            "mode": "team",
            "year": self.config.year,
            "extracted_at": datetime.utcnow().isoformat(),
            "counts": {
                "users": len(users),
                "projects": len(projects),
                "commits": len(all_commits),
                "merge_requests": len(all_merge_requests),
                "issues": len(all_issues),
                "pipelines": len(all_pipelines)
            }
        }
        self.save_json("extraction_summary.json", summary)
        
        print("\n✅ Extraction complete!")
        print(f"   👥 Users: {len(users)}")
        print(f"   📁 Projects: {len(projects)}")
        print(f"   📝 Commits: {len(all_commits)}")
        print(f"   🔀 Merge Requests: {len(all_merge_requests)}")
        print(f"   🐛 Issues: {len(all_issues)}")
        print(f"   🚀 Pipelines: {len(all_pipelines)}")
        
        return summary
    
    def run(self) -> dict:
        """Run extraction based on mode."""
        if self.config.mode == "personal":
            return self.extract_personal()
        else:
            return self.extract_team()


def main():
    """CLI entry point."""
    import os
    
    gitlab_url = os.getenv("GITLAB_URL")
    gitlab_token = os.getenv("GITLAB_TOKEN")
    year = int(os.getenv("RECAP_YEAR", "2025"))
    mode = os.getenv("MODE", "personal")
    
    if not gitlab_url or not gitlab_token:
        print("❌ Error: GITLAB_URL and GITLAB_TOKEN environment variables required")
        sys.exit(1)
    
    config = RuntimeConfig(
        gitlab_url=gitlab_url,
        gitlab_token=gitlab_token,
        year=year,
        mode=mode
    )
    
    extractor = DataExtractor(config)
    extractor.run()


if __name__ == "__main__":
    main()
