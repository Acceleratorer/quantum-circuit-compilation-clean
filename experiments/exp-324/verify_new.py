"""Whole-input one-shot and optional limited verification of new public InvSqrt."""
import argparse,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-307'))
import checkpoint_runner as runner
SOURCE='f242c80292c007638618799191bfb8e65c37cb71a0f6ef260f69d51f8d13c660';VERIFIER='ddef520dec6b68d1cf0a6f328ddd36d79eb84570b9192cf3f7acaf073f06733a';RUNNER='137aa2fe3b1a342e4812dada26876164c80d76dc20eb6a15bb30dbeb46b837e2'
def main():
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('one-shot','full64'));p.add_argument('--output',type=Path,required=True);p.add_argument('--workers',type=int,default=2);a=p.parse_args()
 assert runner.digest_bytes(Path(runner.__file__).read_bytes())==RUNNER
 settings=runner.settings_for('tmp/exp323/lijian_invsqrt.kmb','tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py',3133452,'',SOURCE);assert settings['verifier_sha256']==VERIFIER
 settings['batch_size']=2044;settings['spec']['shots_per_x']=1 if a.mode=='one-shot' else 64;settings['source_submission_refs']=['lijiancheng123/33-91788','youdai0429/33-91788'];settings['coordinator_sha256']=runner.digest_bytes(Path(__file__).read_bytes())
 metrics=runner.parallel(settings,a.workers,a.output);print(metrics,flush=True)
if __name__=='__main__':main()
