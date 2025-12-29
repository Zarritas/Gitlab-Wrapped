"""
Metrics Orchestrator
Runs the metrics calculation pipeline.
"""
import sys
import os
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.metrics.calculator import MetricsCalculator


def main():
    """CLI entry point."""
    mode = os.getenv("MODE", "personal")
    year = int(os.getenv("RECAP_YEAR", "2025"))
    
    calculator = MetricsCalculator(mode=mode, year=year)
    calculator.run()


if __name__ == "__main__":
    main()
