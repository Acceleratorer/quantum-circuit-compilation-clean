"""Test simultaneous removal of subsets of adjacent controlled CCZ sites."""
from window import OUT, SOURCE, PIN, hashlib, km, json, trace, guard_times


def audit(group, targets, changes, snapshots, times, lines):
    # Keep all 65,536 consecutive low inputs and 8,192 uniform examples.
    keep = (1 << 73728)-1
    basis = {}

    def add(v):
        while v:
            k = v.bit_length()
            if k not in basis:
                basis[k] = v
                return True
            v ^= basis[k]
        return False

    for site in group:
        mask = targets[site][0] & keep
        start = times[site]
        base = start//64*64
        q = list(snapshots[base])
        for pos, x, v in changes:
            if base <= pos < start:
                q[x] = v
        q = [v & mask for v in q]
        add(mask)
        for i, a in enumerate(q):
            add(a)
            for b in q[:i]:
                add(a & b)
        for pos, x, v in changes:
            if not start <= pos <= group[-1]+32:
                continue
            # Including intermediate swap values relaxes the span test.
            q[x] = v & mask
            add(q[x])
            for b in q:
                add(q[x] & b)
    rank = len(basis)
    for site in group:
        add(targets[site][1] & keep)
    return dict(sites=group, columns_rank=rank, added_rank=len(basis)-rank,
                nullity=len(group)-(len(basis)-rank))


if __name__ == "__main__":
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == PIN
    lines = str(km.Circuit.from_file(SOURCE, format="kmb")).splitlines()
    targets, changes, snapshots = trace(lines, 445)
    times = guard_times(lines)
    groups = []
    for site in targets:
        if not groups or site-groups[-1][-1] > 64:
            groups.append([])
        groups[-1].append(site)
    report = []
    for group in groups:
        if len(group) > 1:
            report.append(audit(group, targets, changes, snapshots, times, lines))
            print(report[-1], flush=True)
    (OUT / "joint.json").write_text(json.dumps(report, indent=2) + "\n")
