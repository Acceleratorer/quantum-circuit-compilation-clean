"""Resume exactly after an interruption; reject mismatched checkpoint prefixes."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from checkpoint_runner import checkpoint_rows


def result(task):return [1,[.25,task],task,0,1]


with TemporaryDirectory() as directory:
    path=Path(directory)/'checkpoint.json';tasks=list(range(100));settings={'salt':'test'}
    calls=[]
    def interrupted(task):
        calls.append(task)
        if len(calls)==34:raise RuntimeError('Simulated interruption')
        return result(task)
    try:checkpoint_rows(interrupted,tasks,settings,0,2,path)
    except RuntimeError:pass
    else:raise AssertionError('Interruption not reached')
    saved=json.loads(path.read_text());assert len(saved['rows'])==32
    calls=[]
    def resumed(task):calls.append(task);return result(task)
    final=checkpoint_rows(resumed,tasks,settings,0,2,path)
    assert calls==list(range(64,100,2))
    assert final['rows']==[[i,result(i)] for i in range(0,100,2)]
    invalid=[]
    for key,value in [('settings_sha256','bad'),('task_sha256','bad'),('workers',3),('shard',1)]:
        bad=deepcopy(saved);bad[key]=value;invalid.append(bad)
    bad=deepcopy(saved);bad['rows'].reverse();invalid.append(bad)
    bad=deepcopy(saved);bad['rows'][1][0]=0;invalid.append(bad)
    bad=deepcopy(saved);bad['rows'][0][1][1][0]=float('nan');invalid.append(bad)
    bad=deepcopy(saved);bad['rows'][0][1][2]=-1;invalid.append(bad)
    for bad in invalid:
        path.write_text(json.dumps(bad))
        try:checkpoint_rows(result,tasks,settings,0,2,path)
        except AssertionError:pass
        else:raise AssertionError('Malformed checkpoint accepted')
print('PASS: interrupted prefix resumed without redoing persisted tasks; 8 invalid checkpoints rejected')
