"""Sokoban fewest-push solver (make.fun Sokoban Blitz).

Reads /input/<id>.in, writes /output/<id>.out (or stdin -> stdout when /input is absent).
Breadth-first search over pushes: every edge is one push, so the first layer that reaches a
solved state is the exact minimum. A state is (sorted box cells, canonical player cell), the
canonical cell being the smallest cell of the player's walkable area. Boxes are never pushed onto
dead cells (cells from which no sequence of pushes can reach a goal), and a 2x2 freeze check
drops states where a pushed box locks into a block of walls/boxes that is not all on goals.
"""
import os
import sys


def solve(rows, R, C):
    N = R * C
    wall = [True] * N
    goals = set()
    boxes = []
    player = -1
    for r in range(R):
        line = rows[r]
        base = r * C
        for c in range(C):
            ch = line[c] if c < len(line) else '#'
            i = base + c
            if ch == '#':
                continue
            wall[i] = False
            if ch in 'G*+':
                goals.add(i)
            if ch in 'B*':
                boxes.append(i)
            if ch in 'P+':
                player = i
    nb = len(boxes)
    if nb == 0 or all(b in goals for b in boxes):
        return 0
    if nb > len(goals):
        return -1

    dirs = (1, -1, C, -C)
    # Neighbour lists of open cells (levels are walled in, so i +/- d never leaves the grid).
    nbr = [None] * N
    for i in range(N):
        if not wall[i]:
            nbr[i] = [i + d for d in dirs if not wall[i + d]]

    # Live cells: reachable by pulling a box away from some goal.
    live = [False] * N
    stack = list(goals)
    for g in stack:
        live[g] = True
    while stack:
        x = stack.pop()
        for d in dirs:
            y = x + d
            if not wall[y] and not live[y] and not wall[y + d]:
                live[y] = True
                stack.append(y)
    for b in boxes:
        if not live[b] and b not in goals:
            return -1

    isgoal = [False] * N
    for g in goals:
        isgoal[g] = True

    def frozen(bset, b):
        # Simple 2x2 freeze: any 2x2 square containing b made only of walls and boxes,
        # with at least one box off-goal, can never be undone.
        for dx in (1, -1):
            for dy in (C, -C):
                cells = (b, b + dx, b + dy, b + dx + dy)
                ok = True
                offgoal = False
                for q in cells:
                    if wall[q]:
                        continue
                    if q in bset:
                        if not isgoal[q]:
                            offgoal = True
                        continue
                    ok = False
                    break
                if ok and offgoal:
                    return True
        return False

    start_boxes = tuple(sorted(boxes))
    bset0 = set(start_boxes)

    def reach(p, bset):
        seen = {p}
        st = [p]
        pop = st.pop
        app = st.append
        add = seen.add
        while st:
            x = pop()
            for y in nbr[x]:
                if y not in seen and y not in bset:
                    add(y)
                    app(y)
        return seen

    area0 = reach(player, bset0)
    visited = {(start_boxes, min(area0))}
    frontier = [(start_boxes, area0)]
    depth = 0
    while frontier:
        depth += 1
        nxt = []
        for bx, area in frontier:
            bset = set(bx)
            for k in range(nb):
                b = bx[k]
                for d in dirs:
                    t = b + d
                    if wall[t] or t in bset or not live[t] or (b - d) not in area:
                        continue
                    nbs = bset.copy()
                    nbs.discard(b)
                    nbs.add(t)
                    if not isgoal[t] and frozen(nbs, t):
                        continue
                    if all(isgoal[q] for q in nbs):
                        return depth
                    nb_t = tuple(sorted(nbs))
                    a2 = reach(b, nbs)
                    key = (nb_t, min(a2))
                    if key in visited:
                        continue
                    visited.add(key)
                    nxt.append((nb_t, a2))
        frontier = nxt
    return -1


def run(text):
    lines = text.split('\n')
    T = int(lines[0].split()[0])
    pos = 1
    out = []
    for _ in range(T):
        while not lines[pos].strip():
            pos += 1
        R, C = map(int, lines[pos].split())
        rows = [l.rstrip('\r') for l in lines[pos + 1:pos + 1 + R]]
        pos += 1 + R
        out.append(str(solve(rows, R, C)))
    return '\n'.join(out) + '\n'


def main():
    if os.path.isdir('/input'):
        os.makedirs('/output', exist_ok=True)
        for name in os.listdir('/input'):
            if name.endswith('.in'):
                with open(os.path.join('/input', name)) as f:
                    res = run(f.read())
                with open(os.path.join('/output', name[:-3] + '.out'), 'w') as f:
                    f.write(res)
    else:
        sys.stdout.write(run(sys.stdin.read()))


main()
