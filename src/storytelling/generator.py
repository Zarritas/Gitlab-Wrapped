"""
Storytelling Generator
Converts metrics into narrative slides for the Wrapped experience.
"""
import json
from pathlib import Path
from datetime import datetime
from typing import Any

from ..config import METRICS_DIR


class StoryGenerator:
    """Generates narrative content from metrics."""
    
    def __init__(self, year: int = 2025, mode: str = "personal"):
        self.year = year
        self.mode = mode
        self.metrics_dir = METRICS_DIR
        self.metrics = {}
    
    def load_metrics(self) -> dict:
        """Load metrics from file."""
        filepath = self.metrics_dir / "recap_metrics.json"
        with open(filepath, 'r', encoding='utf-8') as f:
            self.metrics = json.load(f)
        return self.metrics
    
    def save_story(self, story: dict) -> Path:
        """Save story to file."""
        filepath = self.metrics_dir / "recap_story.json"
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(story, f, ensure_ascii=False, indent=2)
        return filepath
    
    def generate_personal_story(self) -> dict:
        """Generate story for personal mode."""
        m = self.metrics
        base = m.get("base", {})
        activity = m.get("activity", {})
        projects = m.get("projects", {})
        reviews = m.get("reviews", {})
        achievements = m.get("achievements", [])
        
        slides = []
        
        # Slide 1: Welcome
        slides.append({
            "id": "welcome",
            "type": "intro",
            "title": f"Tu {self.year} en GitLab",
            "subtitle": "Vamos a ver qué lograste este año...",
            "animation": "fade-in"
        })
        
        # Slide 2: Commits total
        commits = base.get("commits", {})
        slides.append({
            "id": "commits",
            "type": "stat",
            "title": "Commits",
            "value": commits.get("total", 0),
            "description": f"Escribiste {commits.get('additions', 0):,} líneas de código",
            "subtext": f"y eliminaste {commits.get('deletions', 0):,} líneas",
            "emoji": "📝",
            "animation": "count-up"
        })
        
        # Slide 3: Most active day
        most_active = activity.get("most_active_date")
        if most_active:
            slides.append({
                "id": "peak_day",
                "type": "highlight",
                "title": "Tu día más productivo",
                "value": most_active,
                "description": f"{activity.get('most_active_date_commits', 0)} commits en un solo día!",
                "emoji": "🔥",
                "animation": "zoom-in"
            })
        
        # Slide 4: Weekly pattern
        best_day = activity.get("most_active_day", "")
        slides.append({
            "id": "best_day",
            "type": "stat",
            "title": f"Los {best_day}s son tu día",
            "description": "Tu día más activo de la semana",
            "data": activity.get("by_day", {}),
            "chart_type": "bar",
            "emoji": "📅",
            "animation": "slide-in"
        })
        
        # Slide 5: Merge Requests
        mrs = base.get("merge_requests", {})
        slides.append({
            "id": "merge_requests",
            "type": "stat",
            "title": "Merge Requests",
            "value": mrs.get("merged", 0),
            "description": f"De {mrs.get('total', 0)} MRs creados",
            "subtext": f"Tiempo promedio de merge: {reviews.get('avg_review_hours', 0):.0f}h",
            "emoji": "🔀",
            "animation": "count-up"
        })
        
        # Slide 6: Projects
        top_project = projects.get("top_projects", [{}])[0] if projects.get("top_projects") else {}
        slides.append({
            "id": "top_project",
            "type": "highlight",
            "title": "Tu proyecto favorito",
            "value": top_project.get("name", "").split("/")[-1] if top_project.get("name") else "N/A",
            "description": f"{top_project.get('commits', 0)} commits",
            "subtext": f"Contribuiste a {projects.get('project_count', 0)} proyectos este año",
            "emoji": "📁",
            "animation": "fade-in"
        })
        
        # Slide 7: Streak
        streak = activity.get("streak_days", 0)
        if streak > 1:
            slides.append({
                "id": "streak",
                "type": "achievement",
                "title": "Racha de commits",
                "value": f"{streak} días",
                "description": "Tu racha más larga de commits consecutivos",
                "emoji": "🔥",
                "animation": "pulse"
            })
        
        # Slide 8: Achievements
        if achievements:
            slides.append({
                "id": "achievements",
                "type": "achievements",
                "title": "Tus logros",
                "achievements": achievements,
                "animation": "stagger"
            })
        
        # Slide 9: Summary
        slides.append({
            "id": "summary",
            "type": "summary",
            "title": f"Eso fue tu {self.year}",
            "stats": [
                {"label": "Commits", "value": commits.get("total", 0)},
                {"label": "MRs Merged", "value": mrs.get("merged", 0)},
                {"label": "Proyectos", "value": projects.get("project_count", 0)},
                {"label": "Líneas escritas", "value": commits.get("additions", 0)}
            ],
            "footer": "¡Sigue así! 🚀",
            "animation": "fade-in"
        })
        
        return {
            "year": self.year,
            "mode": "personal",
            "generated_at": datetime.utcnow().isoformat(),
            "slides": slides,
            "total_slides": len(slides)
        }
    
    def generate_team_story(self) -> dict:
        """Generate story for team mode."""
        m = self.metrics
        base = m.get("base", {})
        activity = m.get("activity", {})
        projects = m.get("projects", {})
        authors = m.get("authors", {})
        achievements = m.get("achievements", {})
        
        slides = []
        
        # Slide 1: Welcome
        slides.append({
            "id": "welcome",
            "type": "intro",
            "title": f"GitLab Wrapped {self.year}",
            "subtitle": "Un año de código, colaboración y café ☕",
            "animation": "fade-in"
        })
        
        # Slide 2: Team overview
        commits = base.get("commits", {})
        slides.append({
            "id": "team_commits",
            "type": "stat",
            "title": "Como equipo hicimos",
            "value": commits.get("total", 0),
            "suffix": "commits",
            "description": f"{commits.get('additions', 0):,} líneas añadidas",
            "emoji": "📝",
            "animation": "count-up"
        })
        
        # Slide 3: Contributors
        slides.append({
            "id": "contributors",
            "type": "stat",
            "title": "Desarrolladores activos",
            "value": len(authors),
            "description": "Contribuyeron este año",
            "emoji": "👥",
            "animation": "count-up"
        })
        
        # Slide 4: Top Committer
        if achievements.get("top_committer"):
            tc = achievements["top_committer"]
            slides.append({
                "id": "top_committer",
                "type": "achievement",
                "title": "🏆 Top Committer",
                "value": tc["alias"],
                "description": f"{tc['commits']} commits",
                "animation": "zoom-in"
            })
        
        # Slide 5: Merge Hero
        if achievements.get("merge_hero"):
            mh = achievements["merge_hero"]
            slides.append({
                "id": "merge_hero",
                "type": "achievement",
                "title": "🦸 Merge Hero",
                "value": mh["alias"],
                "description": f"{mh['mrs_merged']} MRs merged",
                "animation": "zoom-in"
            })
        
        # Slide 6: Night Owl
        if achievements.get("night_owl"):
            no = achievements["night_owl"]
            slides.append({
                "id": "night_owl",
                "type": "achievement",
                "title": "🦉 Night Owl",
                "value": no["alias"],
                "description": f"{no['night_commits']} commits nocturnos",
                "subtext": "Entre 22:00 y 06:00",
                "animation": "fade-in"
            })
        
        # Slide 7: Friday Pusher
        if achievements.get("friday_pusher"):
            fp = achievements["friday_pusher"]
            slides.append({
                "id": "friday_pusher",
                "type": "achievement",
                "title": "😈 Friday Pusher",
                "value": fp["alias"],
                "description": f"{fp['friday_commits']} commits en viernes",
                "animation": "shake"
            })
        
        # Slide 8: Activity heatmap
        slides.append({
            "id": "activity_heatmap",
            "type": "chart",
            "title": "Cuándo codeamos",
            "chart_type": "heatmap",
            "data": {
                "by_day": activity.get("by_day", {}),
                "by_hour": activity.get("by_hour", {})
            },
            "animation": "fade-in"
        })
        
        # Slide 9: Project of the year
        top_project = projects.get("top_projects", [{}])[0] if projects.get("top_projects") else {}
        if top_project:
            slides.append({
                "id": "project_of_year",
                "type": "highlight",
                "title": "🌟 Proyecto del Año",
                "value": top_project.get("name", "").split("/")[-1],
                "description": f"{top_project.get('total_activity', 0)} actividades",
                "animation": "zoom-in"
            })
        
        # Slide 10: Pipelines
        pipelines = base.get("pipelines", {})
        slides.append({
            "id": "pipelines",
            "type": "stat",
            "title": "CI/CD",
            "value": pipelines.get("total", 0),
            "suffix": "pipelines",
            "description": f"{pipelines.get('success_rate', 0)}% de éxito",
            "emoji": "🚀",
            "animation": "count-up"
        })
        
        # Slide 11: Final summary
        mrs = base.get("merge_requests", {})
        issues = base.get("issues", {})
        slides.append({
            "id": "summary",
            "type": "summary",
            "title": f"Eso fue {self.year}",
            "stats": [
                {"label": "Commits", "value": commits.get("total", 0)},
                {"label": "MRs Merged", "value": mrs.get("merged", 0)},
                {"label": "Issues Cerrados", "value": issues.get("closed", 0)},
                {"label": "Proyectos", "value": projects.get("project_count", 0)}
            ],
            "footer": "¡Gracias por otro año increíble! 🎉",
            "animation": "confetti"
        })
        
        return {
            "year": self.year,
            "mode": "team",
            "generated_at": datetime.utcnow().isoformat(),
            "slides": slides,
            "total_slides": len(slides)
        }
    
    def run(self) -> dict:
        """Generate the story based on mode."""
        print("📖 Starting Story Generation")
        print(f"   Mode: {self.mode}")
        print(f"   Year: {self.year}")
        print()
        
        # Load metrics
        print("📥 Loading metrics...")
        self.load_metrics()
        
        # Generate story
        print("✍️ Generating story...")
        if self.mode == "personal":
            story = self.generate_personal_story()
        else:
            story = self.generate_team_story()
        
        # Save story
        print("💾 Saving story...")
        self.save_story(story)
        
        print(f"\n✅ Story generated with {story['total_slides']} slides!")
        
        return story
