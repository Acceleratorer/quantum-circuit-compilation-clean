"""Run from the repository root using python -m experiments.exp-f178.run."""
import json
from pathlib import Path

from src.chemistry.refit import run
from src.chemistry.rotations import rotate


if __name__ == '__main__':
    print(json.dumps(run(Path(__file__).resolve().parent, rotate), indent=2))
