import sys
from bisect import bisect_right


def solve_mitm(items, cap):
    half = len(items) // 2
    left, right = items[:half], items[half:]

    def enumerate_side(part):
        states = [(0, 0)]
        for w, v in part:
            states += [(sw + w, sv + v) for sw, sv in states if sw + w <= cap]
        states.sort()
        pruned_w, pruned_v = [], []
        best = -1
        for w, v in states:
            if v > best:
                if pruned_w and pruned_w[-1] == w:
                    pruned_v[-1] = v
                else:
                    pruned_w.append(w)
                    pruned_v.append(v)
                best = v
        return pruned_w, pruned_v

    rw, rv = enumerate_side(right)
    best = 0
    # Enumerate the left side without materialising a second pruned list.
    stack = [(0, 0, 0)]
    while stack:
        idx, w, v = stack.pop()
        if idx == len(left):
            j = bisect_right(rw, cap - w) - 1
            total = v + (rv[j] if j >= 0 else 0)
            if total > best:
                best = total
            continue
        iw, iv = left[idx]
        stack.append((idx + 1, w, v))
        if w + iw <= cap:
            stack.append((idx + 1, w + iw, v + iv))
    return best


def solve_dp_capacity(items, cap):
    dp = [0] * (cap + 1)
    for w, v in items:
        # Descending capacity prevents reusing the same item.
        row = dp
        for c in range(cap, w - 1, -1):
            cand = row[c - w] + v
            if cand > row[c]:
                row[c] = cand
    return dp[cap]


def solve_dp_value(items, cap, total_value):
    inf = cap + 1
    dp = [inf] * (total_value + 1)
    dp[0] = 0
    reached = 0
    for w, v in items:
        upper = reached
        for val in range(upper, -1, -1):
            nw = dp[val] + w
            if nw < dp[val + v]:
                dp[val + v] = nw
        reached += v
    for val in range(total_value, -1, -1):
        if dp[val] <= cap:
            return val
    return 0


def solve_pareto(items, cap):
    # Frontier invariant: weights and values both strictly increase,
    # so no kept state dominates another kept state.
    fw = [0]
    fv = [0]
    for w, v in items:
        merged_w = []
        merged_v = []
        i = j = 0
        n = len(fw)
        best = -1
        # Merge the old frontier with itself shifted by this item.
        while i < n or j < n:
            if j >= n or (i < n and fw[i] <= fw[j] + w):
                cw, cv = fw[i], fv[i]
                i += 1
            else:
                cw, cv = fw[j] + w, fv[j] + v
                j += 1
                if cw > cap:
                    # Shifted weights only grow from here.
                    j = n
                    continue
            if cv > best:
                if merged_w and merged_w[-1] == cw:
                    merged_v[-1] = cv
                else:
                    merged_w.append(cw)
                    merged_v.append(cv)
                best = cv
        fw, fv = merged_w, merged_v
    return fv[-1]


def solve_one(items, cap):
    base = 0
    usable = []
    for w, v in items:
        if v <= 0:
            continue
        if w == 0:
            base += v
        elif w <= cap:
            usable.append((w, v))
    if not usable or cap == 0:
        return base
    # An item that fits together with everything else needs no search.
    if sum(w for w, _ in usable) <= cap:
        return base + sum(v for _, v in usable)
    n = len(usable)
    total_value = sum(v for _, v in usable)
    if n <= 36:
        return base + solve_mitm(usable, cap)
    if cap <= 400000 and n * cap <= 30000000:
        return base + solve_dp_capacity(usable, cap)
    if total_value <= 400000 and n * total_value <= 30000000:
        return base + solve_dp_value(usable, cap, total_value)
    return base + solve_pareto(usable, cap)


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    pos = 0
    t = data[pos]
    pos += 1
    out = []
    for _ in range(t):
        if pos + 1 >= len(data):
            break
        n, cap = data[pos], data[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            if pos + 1 >= len(data):
                break
            items.append((data[pos], data[pos + 1]))
            pos += 2
        out.append(str(solve_one(items, cap)))
    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    main()
