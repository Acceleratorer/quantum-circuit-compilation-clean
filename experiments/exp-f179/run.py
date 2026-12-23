"""Run from the repository root using python -m experiments.exp-f179.run."""
import json
from pathlib import Path

from src.chemistry.refit import run
from src.chemistry.joint import joint


if __name__ == '__main__':
    print(json.dumps(run(Path(__file__).resolve().parent, joint), indent=2))
