import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.tools.assemble_xor import assemble

if __name__ == "__main__":
    assemble("exp-f207", "exp-f207")
