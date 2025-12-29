"""
Transform Orchestrator
Runs the data normalization pipeline.
"""
import sys
import os
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.transform.normalizer import DataNormalizer


def main():
    """CLI entry point."""
    mode = os.getenv("MODE", "personal")
    
    normalizer = DataNormalizer(mode=mode)
    normalizer.run()


if __name__ == "__main__":
    main()
