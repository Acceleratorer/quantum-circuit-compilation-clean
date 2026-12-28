import collections, random, sys
sys.path.insert(0, "../exp-c007")
from reuse import parse
rows = parse(sys.argv[1])
# expected executions per line over random measurement outcomes (control flow only depends on outcomes)
runs, hits = 4000, collections.Counter()
rng = random.Random(1)
prog = []
for line, op, args, cond in rows:
    prog.append((line, op, int(args[1][1:]) if op == "HMR" else int(args[0][1:]) if op == "BIT_INVERT" else None, cond))
prog = [r for r in prog if r[1] in ("HMR", "BIT_INVERT", "PUSH_CONDITION", "POP_CONDITION", "CCX", "CCZ", "CSWAP") ]
for _ in range(runs):
    bit, stack = {}, [True]
    for line, op, b, cond in prog:
        if op == "POP_CONDITION":
            stack.pop(); continue
        on = stack[-1] and (cond is None or bit.get(cond, 0))
        if op == "PUSH_CONDITION": stack.append(on)
        elif not on: continue
        elif op == "HMR": bit[b] = rng.getrandbits(1)
        elif op == "BIT_INVERT": bit[b] = bit.get(b, 0) ^ 1
        else: hits[line] += 1
paid = {l: hits[l] / runs for l, op, a, c in rows if op in ("CCX", "CCZ", "CSWAP")}
kind = {l: op for l, op, a, c in rows}
print("mean Toffolis %.3f (static %d)" % (sum(paid.values()), len(paid)))
# top-level conditional blocks that hold paid gates
depth, start, cond0, blocks = 0, None, None, []
for line, op, args, cond in rows:
    if op == "PUSH_CONDITION":
        if depth == 0: start, cond0 = line, cond
        depth += 1
    elif op == "POP_CONDITION":
        depth -= 1
        if depth == 0:
            g = [l for l in paid if start < l < line]
            if g: blocks.append((start, line, cond0, sum(paid[l] for l in g), collections.Counter(kind[l] for l in g)))
inline = [l for l, op, a, c in rows if op in ("CCX", "CCZ", "CSWAP") and c is not None]
tot = sum(b[3] for b in blocks)
print(len(blocks), "conditional blocks with paid gates, expected Toffolis %.3f; inline-conditional paid gates %d (%.3f)" % (tot, len(inline), sum(paid[l] for l in inline)))
for b in blocks: print("lines %d-%d if b%s: expected %.3f  %s" % (b[0], b[1], b[2], b[3], dict(b[4])))
