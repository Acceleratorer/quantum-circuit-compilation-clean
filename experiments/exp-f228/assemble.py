"""Package with the same Kaliden and M15 inputs as exp-f226."""
from importlib import import_module
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

if __name__ == "__main__":
    import_module("experiments.exp-f226.assemble").package(HERE)
