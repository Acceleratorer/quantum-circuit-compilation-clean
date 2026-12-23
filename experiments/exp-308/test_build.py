"""Invalid or incomplete functional receipts must not authorize packaging."""
from build_best import check_receipt,INV,BASE_COST

good=dict(status='PASS',circuit_sha256=INV,verified_shots=200540928,score=59181.8,
          num_qubits=36,toffoli_equivalent=59181.8/36,worst_error_over_tolerance=.9998)
check_receipt(good,200540928)
for key,value in [('status','FAIL'),('circuit_sha256','0'*64),('verified_shots',200540927),
                  ('verified_shots',200540928.0),('score',True),('score',float('nan')),
                  ('score',float('inf')),('score',-1.),('score',BASE_COST),('num_qubits',35),
                  ('toffoli_equivalent',1.),('worst_error_over_tolerance',1.00001),
                  ('worst_error_over_tolerance',float('nan')),('worst_error_over_tolerance',True)]:
    try:check_receipt({**good,key:value},200540928)
    except AssertionError:pass
    else:raise AssertionError(f'Invalid {key} accepted')
print('PASS: full receipt boundary and 14 malformed receipt cases')
