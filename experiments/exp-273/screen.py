"""Apply exp-272's bounded Chemistry grouped dual to the exp-270 dictionary."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).parents[1]/'exp-272'))
from pcg import run

MAPPING_SHA='175726ca19c1ab6032a5572eb8ae543418127fac4608cb66ad43d3d503293c79'


if __name__=='__main__':
    run(mapping_path=Path('tmp/exp270/b126_mapping.npz'),
        root=Path('tmp/exp273'),mapping_sha=MAPPING_SHA)
