"""Version banners must not hide a previously accepted submission."""
from poll_submission import parse_submissions_csv

table='ref,fileName,date,description,status,publicScore,privateScore\r\n\r\n60284485,submission.zip,2026-12-22,"exp308: V11, first line\nsecond line",SubmissionStatus.PENDING,,\r\n'
plain=parse_submissions_csv(table)
assert len(plain)==1 and plain[0]['ref']=='60284485'
assert plain[0]['description']=='exp308: V11, first line\nsecond line'
for prefix in ['', '\ufeff', 'Warning: Looks like you are using an outdated kaggle version\n', 'A banner\r\n\r\n']:
    assert parse_submissions_csv(prefix+table)==plain
for malformed in ['', 'Warning only\n', 'ref,status\n60284485,PENDING\n']:
    try:parse_submissions_csv(malformed)
    except ValueError:pass
    else:raise AssertionError('Missing or malformed CSV header accepted')
print('PASS: banners/BOM, quoted multiline fields and missing/malformed-header cases')
