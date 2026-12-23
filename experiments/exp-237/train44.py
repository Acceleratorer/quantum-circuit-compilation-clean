"""Use the checked continuous-vector optimizer on the exp-216 44-column fit."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-236'))
from train import run


if __name__=='__main__':
    run(*sys.argv[1:5],maxiter=int(sys.argv[5]) if len(sys.argv)>5 else 100)
