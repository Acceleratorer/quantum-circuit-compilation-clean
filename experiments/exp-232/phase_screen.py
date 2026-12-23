"""Record phase-folding results for the parent and contracted inverse."""
import io
import sys
import json
from contract import km,load
from phases import fold


if __name__=='__main__':
    records = []
    for path in sys.argv[1:]:
        if path.endswith('.zip'):
            lines = load(path)
        else:
            with open(path,'rb') as source:
                c = km.Circuit.from_file(source,format='kmb')
            buf = io.BytesIO()
            c.to_file(buf,format='kmx')
            lines = buf.getvalue().decode().splitlines()
        _,changes = fold(lines)
        records.append(dict(path=path,changes=changes))
    print(json.dumps(records,indent=2))
