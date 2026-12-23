"""Coverage and fingerprint checks reject incomplete or mismatched shards."""
from copy import deepcopy
from windows_runner import DEFAULT_CIRCUIT_SHA,fingerprint,merge_payloads,settings_for


def check():
    assert settings_for.__defaults__==(DEFAULT_CIRCUIT_SHA,)
    for bad in ('', 'G'*64, 'a'*63):
        try:settings_for('missing','missing',19600,'',bad)
        except AssertionError:pass
        else:raise AssertionError('Malformed expected circuit SHA accepted')
    settings={'example':'settings'}
    tasks=[(i,i+1,i+100) for i in range(7)]
    payloads=[dict(kind='raw_chunk_results',settings_sha256=fingerprint(settings),
                   task_sha256=fingerprint(tasks),task_count=7,shard=s,workers=2,
                   rows=[[i,[123,[0.25,-1],20+i,0,5]] for i in range(s,7,2)]) for s in range(2)]
    merged=merge_payloads(payloads,settings,tasks,2)
    assert [row[2] for row in merged]==list(range(20,27))
    assert all(type(row[1]) is tuple for row in merged)
    invalid=[]
    for key,value in [('settings_sha256','bad'),('task_sha256','bad'),('task_count',6),
                      ('workers',3),('kind','PASS'),('shard',1)]:
        p=deepcopy(payloads);p[0][key]=value;invalid.append(p)
    p=deepcopy(payloads);p[0]['rows'].pop();invalid.append(p)
    p=deepcopy(payloads);p[0]['rows'].reverse();invalid.append(p)
    p=deepcopy(payloads);p[0]['rows'][0][0]=1;invalid.append(p)
    p=deepcopy(payloads);p[0]['rows'][0][1][1][0]=float('nan');invalid.append(p)
    p=deepcopy(payloads);p[0]['rows'][0][1][2]=-1;invalid.append(p)
    for p in invalid:
        try:merge_payloads(p,settings,tasks,2)
        except AssertionError:pass
        else:raise AssertionError('Invalid shard accepted')
    print(f'PASS: exact ordered raw merge and {len(invalid)} invalid coverage/fingerprint/result cases rejected')


if __name__=='__main__':
    check()
