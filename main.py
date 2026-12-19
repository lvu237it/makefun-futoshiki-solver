import os
from copy import copy


def solve_puzzle(N, grid, less):
    # grid is list of N*N values (0 empty, 1..N given)
    # less is list of (a,b) meaning value at a < value at b
    # bitmask candidates + propagation + MRV backtracking
    all_mask = (1 << N) - 1  # bits for 1..N mapped to bit 0..N-1
    full = all_mask
    cand = [full] * (N * N)
    val = [0] * (N * N)

    # adjacency for inequalities per cell
    gt_of = [[] for _ in range(N * N)]  # cell must be > these cells? no
    # store as (smaller, larger)
    # For propagation: for a < b, a <= b-? we use bounds by masks
    less_pairs = less  # (a,b)

    def set_val(i, v):
        val[i] = v
        cand[i] = 1 << (v - 1)

    # apply givens
    for i in range(N * N):
        if grid[i]:
            set_val(i, grid[i])

    # helper functions
    def lowest_bit(mask):
        return (mask & -mask)

    def mask_min(mask):
        # smallest value (1-based)
        b = mask & -mask
        return b.bit_length()

    def mask_max(mask):
        return mask.bit_length()

    def popcount(mask):
        return mask.bit_count()

    def propagate(cand, val):
        changed = True
        while changed:
            changed = False
            # singles
            for i in range(N * N):
                m = cand[i]
                if m == 0:
                    return None
                if val[i] == 0 and popcount(m) == 1:
                    v = m.bit_length()
                    val[i] = v
                    changed = True
                if val[i] != 0:
                    # eliminate from row/col
                    vbit = 1 << (val[i] - 1)
                    r, c = divmod(i, N)
                    # row
                    base = r * N
                    for cc in range(N):
                        j = base + cc
                        if j == i:
                            continue
                        if cand[j] & vbit:
                            cand[j] &= ~vbit
                            if cand[j] == 0:
                                return None
                            changed = True
                    # col
                    for rr in range(N):
                        j = rr * N + c
                        if j == i:
                            continue
                        if cand[j] & vbit:
                            cand[j] &= ~vbit
                            if cand[j] == 0:
                                return None
                            changed = True
            # inequality propagation
            for a, b in less_pairs:
                ma = cand[a]
                mb = cand[b]
                if ma == 0 or mb == 0:
                    return None
                # a < b => a <= max(b)-1, b >= min(a)+1
                maxb = mask_max(mb)
                # a must be <= maxb-1
                if maxb <= 1:
                    return None
                # remove from a all >= maxb
                # allowed a bits are < maxb => values 1..maxb-1
                allowed_a = (1 << (maxb - 1)) - 1
                new_ma = ma & allowed_a
                if new_ma != ma:
                    cand[a] = new_ma
                    if new_ma == 0:
                        return None
                    changed = True
                    ma = new_ma
                    if popcount(ma) == 1 and val[a] == 0:
                        val[a] = ma.bit_length()
                mina = mask_min(ma)
                # b must be >= mina+1
                if mina >= N:
                    return None
                allowed_b = full & ~((1 << mina) - 1)
                new_mb = mb & allowed_b
                if new_mb != mb:
                    cand[b] = new_mb
                    if new_mb == 0:
                        return None
                    changed = True
                    mb = new_mb
                    if popcount(mb) == 1 and val[b] == 0:
                        val[b] = mb.bit_length()
            # row/col hidden singles not necessary for N<=8, but cheap enough; skip
        return (cand, val)

    res = propagate(cand, val)
    if res is None:
        return None
    cand, val = res

    def dfs(cand, val):
        # find unassigned with smallest domain
        best_i = -1
        best_count = 10
        for i in range(N * N):
            if val[i] == 0:
                pc = popcount(cand[i])
                if pc == 0:
                    return None
                if pc < best_count:
                    best_count = pc
                    best_i = i
                    if pc == 1:
                        break
        if best_i == -1:
            return val[:]  # solved
        m = cand[best_i]
        # try values in ascending order
        v = 1
        while m:
            bit = 1 << (v - 1)
            if m & bit:
                m &= ~bit
                cand2 = cand[:]
                val2 = val[:]
                val2[best_i] = v
                cand2[best_i] = bit
                r = propagate(cand2, val2)
                if r is not None:
                    cand2, val2 = r
                    ans = dfs(cand2, val2)
                    if ans is not None:
                        return ans
            v += 1
        return None

    # if already solved
    if all(v != 0 for v in val):
        return val
    return dfs(cand, val)


def main():
    in_dir = '/input'
    out_dir = '/output'
    name = next(fn for fn in os.listdir(in_dir) if fn.endswith('.in'))
    with open(os.path.join(in_dir, name), 'rb') as f:
        data = f.read().replace(b'\r', b'')
    nums = []
    valn = 0
    in_num = False
    sign = 1
    for b in data:
        if 48 <= b <= 57:
            valn = valn * 10 + (b - 48)
            in_num = True
        else:
            if in_num:
                nums.append(valn)
                valn = 0
                in_num = False
    if in_num:
        nums.append(valn)

    it = iter(nums)
    T = next(it)
    out = []
    for _ in range(T):
        N = next(it); K = next(it)
        grid = [0] * (N * N)
        for r in range(N):
            for c in range(N):
                grid[r * N + c] = next(it)
        less = []
        for _k in range(K):
            r1 = next(it); c1 = next(it); r2 = next(it); c2 = next(it)
            less.append((r1 * N + c1, r2 * N + c2))
        sol = solve_puzzle(N, grid, less)
        if sol is None:
            # should not happen
            sol = grid
        for r in range(N):
            out.append(' '.join(str(sol[r * N + c]) for c in range(N)))
    with open(os.path.join(out_dir, name[:-3] + '.out'), 'w', newline='\n') as f:
        f.write('\n'.join(out))
        f.write('\n')


if __name__ == '__main__':
    main()
