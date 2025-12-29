"""
Metrics Calculator
Calculates base, advanced, and Wrapped achievement metrics.
"""
import json
from pathlib import Path
from datetime import datetime
from dateutil import parser as dateparser
from collections import defaultdict, Counter
from typing import Any

from ..config import PROCESSED_DIR, METRICS_DIR


class MetricsCalculator:
    """Calculates all metrics for GitLab Wrapped."""
    
    def __init__(self, mode: str = "personal", year: int = 2025):
        self.mode = mode
        self.year = year
        self.processed_dir = PROCESSED_DIR
        self.output_dir = METRICS_DIR
        
        # Loaded data
        self.commits = []
        self.merge_requests = []
        self.issues = []
        self.pipelines = []
        self.projects = []
    
    def load_json(self, filename: str) -> Any:
        """Load JSON file from processed directory."""
        filepath = self.processed_dir / filename
        if not filepath.exists():
            return []
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def save_json(self, filename: str, data: Any) -> Path:
        """Save data as JSON file to metrics directory."""
        filepath = self.output_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)
        return filepath
    
    def load_data(self):
        """Load all processed data."""
        self.commits = self.load_json("commits.json")
        self.merge_requests = self.load_json("merge_requests.json")
        self.issues = self.load_json("issues.json")
        self.pipelines = self.load_json("pipelines.json")
        self.projects = self.load_json("projects.json")
    
    # === Base Metrics ===
    
    def calculate_base_metrics(self) -> dict:
        """Calculate totals and basic counts."""
        # MR states
        mrs_open = [mr for mr in self.merge_requests if mr["state"] == "opened"]
        mrs_merged = [mr for mr in self.merge_requests if mr["state"] == "merged"]
        mrs_closed = [mr for mr in self.merge_requests if mr["state"] == "closed"]
        
        # Issue states
        issues_open = [i for i in self.issues if i["state"] == "opened"]
        issues_closed = [i for i in self.issues if i["state"] == "closed"]
        
        # Pipeline statuses
        pipelines_success = [p for p in self.pipelines if p["status"] == "success"]
        pipelines_failed = [p for p in self.pipelines if p["status"] == "failed"]
        
        # Code stats from commits
        total_additions = sum(c.get("additions", 0) for c in self.commits)
        total_deletions = sum(c.get("deletions", 0) for c in self.commits)
        
        return {
            "commits": {
                "total": len(self.commits),
                "additions": total_additions,
                "deletions": total_deletions,
                "net_lines": total_additions - total_deletions
            },
            "merge_requests": {
                "total": len(self.merge_requests),
                "open": len(mrs_open),
                "merged": len(mrs_merged),
                "closed": len(mrs_closed)
            },
            "issues": {
                "total": len(self.issues),
                "open": len(issues_open),
                "closed": len(issues_closed)
            },
            "pipelines": {
                "total": len(self.pipelines),
                "success": len(pipelines_success),
                "failed": len(pipelines_failed),
                "success_rate": round(len(pipelines_success) / len(self.pipelines) * 100, 1) if self.pipelines else 0
            },
            "projects": {
                "total": len(self.projects)
            }
        }
    
    # === By Author Metrics ===
    
    def calculate_author_metrics(self) -> dict:
        """Calculate metrics per author/alias."""
        author_commits = defaultdict(list)
        author_mrs = defaultdict(list)
        author_issues = defaultdict(list)
        
        for commit in self.commits:
            alias = commit.get("author_alias", "unknown")
            author_commits[alias].append(commit)
        
        for mr in self.merge_requests:
            alias = mr.get("author_alias", "unknown")
            author_mrs[alias].append(mr)
        
        for issue in self.issues:
            alias = issue.get("author_alias", "unknown")
            author_issues[alias].append(issue)
        
        authors = {}
        all_aliases = set(author_commits.keys()) | set(author_mrs.keys()) | set(author_issues.keys())
        
        for alias in all_aliases:
            commits = author_commits[alias]
            mrs = author_mrs[alias]
            issues = author_issues[alias]
            
            authors[alias] = {
                "commits": len(commits),
                "additions": sum(c.get("additions", 0) for c in commits),
                "deletions": sum(c.get("deletions", 0) for c in commits),
                "merge_requests": len(mrs),
                "mrs_merged": len([m for m in mrs if m["state"] == "merged"]),
                "issues": len(issues),
                "issues_closed": len([i for i in issues if i["state"] == "closed"])
            }
        
        return authors
    
    # === Activity Patterns ===
    
    def calculate_activity_patterns(self) -> dict:
        """Calculate activity by day of week and hour."""
        day_activity = Counter()
        hour_activity = Counter()
        daily_commits = defaultdict(int)
        
        for commit in self.commits:
            created_at = commit.get("created_at")
            if not created_at:
                continue
            
            try:
                dt = dateparser.parse(created_at)
                day_activity[dt.strftime("%A")] += 1
                hour_activity[dt.hour] += 1
                daily_commits[dt.strftime("%Y-%m-%d")] += 1
            except Exception:
                pass
        
        # Find most and least active days
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        days_activity = {d: day_activity.get(d, 0) for d in day_order}
        
        most_active_day = max(days_activity, key=days_activity.get) if days_activity else None
        least_active_day = min(days_activity, key=days_activity.get) if days_activity else None
        
        # Find most active date
        most_active_date = max(daily_commits, key=daily_commits.get) if daily_commits else None
        most_active_date_count = daily_commits.get(most_active_date, 0)
        
        return {
            "by_day": days_activity,
            "by_hour": dict(sorted(hour_activity.items())),
            "most_active_day": most_active_day,
            "least_active_day": least_active_day,
            "most_active_date": most_active_date,
            "most_active_date_commits": most_active_date_count,
            "streak_days": self._calculate_streak(daily_commits)
        }
    
    def _calculate_streak(self, daily_commits: dict) -> int:
        """Calculate longest commit streak."""
        if not daily_commits:
            return 0
        
        dates = sorted([datetime.strptime(d, "%Y-%m-%d") for d in daily_commits.keys()])
        max_streak = 1
        current_streak = 1
        
        for i in range(1, len(dates)):
            diff = (dates[i] - dates[i-1]).days
            if diff == 1:
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            else:
                current_streak = 1
        
        return max_streak
    
    # === Project Metrics ===
    
    def calculate_project_metrics(self) -> dict:
        """Calculate metrics for each project."""
        project_commits = Counter()
        project_mrs = Counter()
        project_issues = Counter()
        
        for commit in self.commits:
            project_name = commit.get("project_name", "unknown")
            project_commits[project_name] += 1
        
        for mr in self.merge_requests:
            project_name = mr.get("project_name", "unknown")
            project_mrs[project_name] += 1
        
        for issue in self.issues:
            project_name = issue.get("project_name", "unknown")
            project_issues[project_name] += 1
        
        # Top 10 projects by activity
        all_projects = set(project_commits.keys()) | set(project_mrs.keys())
        project_activity = []
        
        for proj in all_projects:
            activity = project_commits[proj] + project_mrs[proj] + project_issues[proj]
            project_activity.append({
                "name": proj,
                "commits": project_commits[proj],
                "merge_requests": project_mrs[proj],
                "issues": project_issues[proj],
                "total_activity": activity
            })
        
        project_activity.sort(key=lambda x: x["total_activity"], reverse=True)
        
        return {
            "top_projects": project_activity[:10],
            "project_count": len(all_projects),
            "most_active_project": project_activity[0]["name"] if project_activity else None
        }
    
    # === Review Time ===
    
    def calculate_review_metrics(self) -> dict:
        """Calculate merge request review time metrics."""
        review_times = []
        
        for mr in self.merge_requests:
            if mr["state"] != "merged" or not mr.get("created_at") or not mr.get("merged_at"):
                continue
            
            try:
                created = dateparser.parse(mr["created_at"])
                merged = dateparser.parse(mr["merged_at"])
                hours = (merged - created).total_seconds() / 3600
                if hours > 0:
                    review_times.append(hours)
            except Exception:
                pass
        
        if not review_times:
            return {"avg_review_hours": 0, "median_review_hours": 0, "fastest_merge_hours": 0}
        
        review_times.sort()
        avg = sum(review_times) / len(review_times)
        median = review_times[len(review_times) // 2]
        fastest = min(review_times)
        
        return {
            "avg_review_hours": round(avg, 1),
            "median_review_hours": round(median, 1),
            "fastest_merge_hours": round(fastest, 2)
        }
    
    # === Wrapped Achievements ===
    
    def calculate_wrapped_achievements(self, author_metrics: dict) -> dict:
        """Calculate fun Wrapped-style achievements."""
        achievements = {}
        
        if not author_metrics:
            return achievements
        
        # Top Committer 🏆
        top_committer = max(author_metrics.items(), key=lambda x: x[1]["commits"])
        achievements["top_committer"] = {
            "alias": top_committer[0],
            "commits": top_committer[1]["commits"],
            "emoji": "🏆",
            "title": "Top Committer"
        }
        
        # Merge Hero 🦸
        merge_hero = max(author_metrics.items(), key=lambda x: x[1]["mrs_merged"])
        achievements["merge_hero"] = {
            "alias": merge_hero[0],
            "mrs_merged": merge_hero[1]["mrs_merged"],
            "emoji": "🦸",
            "title": "Merge Hero"
        }
        
        # Bug Slayer 🐛
        bug_slayer = max(author_metrics.items(), key=lambda x: x[1]["issues_closed"])
        achievements["bug_slayer"] = {
            "alias": bug_slayer[0],
            "issues_closed": bug_slayer[1]["issues_closed"],
            "emoji": "🐛",
            "title": "Bug Slayer"
        }
        
        # Code Writer 📝
        code_writer = max(author_metrics.items(), key=lambda x: x[1]["additions"])
        achievements["code_writer"] = {
            "alias": code_writer[0],
            "additions": code_writer[1]["additions"],
            "emoji": "📝",
            "title": "Code Writer"
        }
        
        # Night Owl 🦉 (commits between 22:00-06:00)
        night_commits = defaultdict(int)
        for commit in self.commits:
            created_at = commit.get("created_at")
            alias = commit.get("author_alias")
            if not created_at or not alias:
                continue
            try:
                dt = dateparser.parse(created_at)
                if dt.hour >= 22 or dt.hour < 6:
                    night_commits[alias] += 1
            except Exception:
                pass
        
        if night_commits:
            night_owl = max(night_commits.items(), key=lambda x: x[1])
            achievements["night_owl"] = {
                "alias": night_owl[0],
                "night_commits": night_owl[1],
                "emoji": "🦉",
                "title": "Night Owl"
            }
        
        # Friday Pusher 😈 (most Friday commits)
        friday_commits = defaultdict(int)
        for commit in self.commits:
            created_at = commit.get("created_at")
            alias = commit.get("author_alias")
            if not created_at or not alias:
                continue
            try:
                dt = dateparser.parse(created_at)
                if dt.weekday() == 4:  # Friday
                    friday_commits[alias] += 1
            except Exception:
                pass
        
        if friday_commits:
            friday_pusher = max(friday_commits.items(), key=lambda x: x[1])
            achievements["friday_pusher"] = {
                "alias": friday_pusher[0],
                "friday_commits": friday_pusher[1],
                "emoji": "😈",
                "title": "Friday Pusher"
            }
        
        # Early Bird 🐦 (most commits 5:00-9:00)
        early_commits = defaultdict(int)
        for commit in self.commits:
            created_at = commit.get("created_at")
            alias = commit.get("author_alias")
            if not created_at or not alias:
                continue
            try:
                dt = dateparser.parse(created_at)
                if 5 <= dt.hour < 9:
                    early_commits[alias] += 1
            except Exception:
                pass
        
        if early_commits:
            early_bird = max(early_commits.items(), key=lambda x: x[1])
            achievements["early_bird"] = {
                "alias": early_bird[0],
                "early_commits": early_bird[1],
                "emoji": "🐦",
                "title": "Early Bird"
            }
        
        return achievements
    
    def calculate_personal_achievements(self, activity: dict) -> dict:
        """Calculate achievements for personal mode."""
        achievements = []
        
        # Activity-based achievements
        if len(self.commits) >= 100:
            achievements.append({
                "title": "Century Maker",
                "description": f"You made {len(self.commits)} commits!",
                "emoji": "💯"
            })
        
        if len(self.commits) >= 500:
            achievements.append({
                "title": "Commit Machine",
                "description": "500+ commits in a year!",
                "emoji": "🤖"
            })
        
        # Streak achievement
        streak = activity.get("streak_days", 0)
        if streak >= 7:
            achievements.append({
                "title": "Week Warrior",
                "description": f"{streak} days commit streak!",
                "emoji": "🔥"
            })
        
        # Night Owl personal
        night_hours = sum(1 for h in range(22, 24) for _ in range(activity.get("by_hour", {}).get(h, 0)))
        night_hours += sum(1 for h in range(0, 6) for _ in range(activity.get("by_hour", {}).get(h, 0)))
        if night_hours > len(self.commits) * 0.3:
            achievements.append({
                "title": "Night Owl",
                "description": "You love coding at night!",
                "emoji": "🦉"
            })
        
        # Weekend warrior
        weekend = activity.get("by_day", {}).get("Saturday", 0) + activity.get("by_day", {}).get("Sunday", 0)
        if weekend > len(self.commits) * 0.2:
            achievements.append({
                "title": "Weekend Warrior",
                "description": "20%+ of commits on weekends!",
                "emoji": "⚔️"
            })
        
        return achievements
    
    def run(self) -> dict:
        """Run all metrics calculations."""
        print("📊 Starting Metrics Calculation")
        print(f"   Mode: {self.mode}")
        print(f"   Year: {self.year}")
        print()
        
        # Load processed data
        print("📥 Loading processed data...")
        self.load_data()
        
        # Calculate all metrics
        print("🔢 Calculating base metrics...")
        base = self.calculate_base_metrics()
        
        print("👥 Calculating author metrics...")
        authors = self.calculate_author_metrics()
        
        print("📅 Calculating activity patterns...")
        activity = self.calculate_activity_patterns()
        
        print("📁 Calculating project metrics...")
        projects = self.calculate_project_metrics()
        
        print("⏱️ Calculating review metrics...")
        reviews = self.calculate_review_metrics()
        
        print("🏆 Calculating achievements...")
        if self.mode == "team":
            achievements = self.calculate_wrapped_achievements(authors)
        else:
            achievements = self.calculate_personal_achievements(activity)
        
        # Compile final metrics
        metrics = {
            "year": self.year,
            "mode": self.mode,
            "generated_at": datetime.utcnow().isoformat(),
            "base": base,
            "authors": authors,
            "activity": activity,
            "projects": projects,
            "reviews": reviews,
            "achievements": achievements
        }
        
        # Save metrics
        print("\n💾 Saving metrics...")
        self.save_json("recap_metrics.json", metrics)
        
        print("\n✅ Metrics calculation complete!")
        print(f"   📝 Total Commits: {base['commits']['total']}")
        print(f"   🔀 Total MRs: {base['merge_requests']['total']}")
        print(f"   🐛 Total Issues: {base['issues']['total']}")
        print(f"   🏆 Achievements: {len(achievements)}")
        
        return metrics
