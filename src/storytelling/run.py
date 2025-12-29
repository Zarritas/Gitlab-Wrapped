"""
Storytelling Orchestrator
Runs the story generation pipeline.
"""
import sys
import os
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.storytelling.generator import StoryGenerator


def main():
    """CLI entry point."""
    mode = os.getenv("MODE", "personal")
    year = int(os.getenv("RECAP_YEAR", "2025"))
    
    generator = StoryGenerator(year=year, mode=mode)
    generator.run()


if __name__ == "__main__":
    main()
