import gc
import os


def solve() -> None:
    gc.disable()
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    in_name = None
    for name in os.listdir(in_dir):
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is None:
        return

    in_path = os.path.join(in_dir, in_name)
    out_path = os.path.join(out_dir, in_name[:-3] + ".out")

    fd = os.open(in_path, os.O_RDONLY)
    raw = os.read(fd, os.fstat(fd).st_size)
    os.close(fd)

    nl = raw.find(b"\n")
    n_b, m_b = raw[:nl].split()
    n = int(n_b)
    m = int(m_b)

    if n == 1:
        ans = b"0\n"
    elif m < n - 1:
        ans = b"-1\n"
    else:
        nums = list(map(int, raw.split()))
        us = nums[2::3]
        vs = nums[3::3]
        ws = nums[4::3]
        parent = list(range(n))
        rem = n - 1
        total = 0

        if m > n * 8:
            # Filter-Kruskal for dense graphs: sample a pivot to sort ~4*n light edges first
            step = max(1, m // 256)
            sample = sorted(ws[::step])
            k = max(1, min(len(sample) - 1, (len(sample) * n * 4) // m))
            pivot = sample[k]
            light = [i for i, w in enumerate(ws) if w <= pivot]
            light.sort(key=ws.__getitem__)
            for i in light:
                u = us[i]
                v = vs[i]
                pu = parent[u]
                pv = parent[v]
                if pu == pv:
                    continue
                while pu != u:
                    gp = parent[pu]
                    parent[u] = gp
                    u = gp
                    pu = parent[u]
                while pv != v:
                    gp = parent[pv]
                    parent[v] = gp
                    v = gp
                    pv = parent[v]
                if u == v:
                    continue
                if u < v:
                    parent[v] = u
                else:
                    parent[u] = v
                total += ws[i]
                rem -= 1
                if rem == 0:
                    break

            if rem > 0:
                for v in range(n):
                    r = v
                    while parent[r] != r:
                        r = parent[r]
                    parent[v] = r

                if rem == 1:
                    best = 1 << 62
                    for i, w in enumerate(ws):
                        if w < best and parent[us[i]] != parent[vs[i]]:
                            best = w
                    if best < (1 << 62):
                        total += best
                        rem = 0
                else:
                    heavy = [
                        i
                        for i, w in enumerate(ws)
                        if w > pivot and parent[us[i]] != parent[vs[i]]
                    ]
                    heavy.sort(key=ws.__getitem__)
                    for i in heavy:
                        u = us[i]
                        v = vs[i]
                        pu = parent[u]
                        pv = parent[v]
                        if pu == pv:
                            continue
                        while pu != u:
                            gp = parent[pu]
                            parent[u] = gp
                            u = gp
                            pu = parent[u]
                        while pv != v:
                            gp = parent[pv]
                            parent[v] = gp
                            v = gp
                            pv = parent[v]
                        if u == v:
                            continue
                        if u < v:
                            parent[v] = u
                        else:
                            parent[u] = v
                        total += ws[i]
                        rem -= 1
                        if rem == 0:
                            break
        else:
            max_w = max(ws)
            if max_w <= 16:
                buckets = [[] for _ in range(max_w + 1)]
                for i, w in enumerate(ws):
                    buckets[w].append(i)
                for w, bucket in enumerate(buckets):
                    for i in bucket:
                        u = us[i]
                        v = vs[i]
                        pu = parent[u]
                        pv = parent[v]
                        if pu == pv:
                            continue
                        while pu != u:
                            gp = parent[pu]
                            parent[u] = gp
                            u = gp
                            pu = parent[u]
                        while pv != v:
                            gp = parent[pv]
                            parent[v] = gp
                            v = gp
                            pv = parent[v]
                        if u == v:
                            continue
                        if u < v:
                            parent[v] = u
                        else:
                            parent[u] = v
                        total += w
                        rem -= 1
                        if rem == 0:
                            break
                    if rem == 0:
                        break
            elif ws.count(0) > (m >> 2):
                # Zero-weight fast path: union 0-weight edges first without sorting them
                for i, w in enumerate(ws):
                    if w != 0:
                        continue
                    u = us[i]
                    v = vs[i]
                    pu = parent[u]
                    pv = parent[v]
                    if pu == pv:
                        continue
                    while pu != u:
                        gp = parent[pu]
                        parent[u] = gp
                        u = gp
                        pu = parent[u]
                    while pv != v:
                        gp = parent[pv]
                        parent[v] = gp
                        v = gp
                        pv = parent[v]
                    if u == v:
                        continue
                    if u < v:
                        parent[v] = u
                    else:
                        parent[u] = v
                    rem -= 1
                    if rem == 0:
                        break
                if rem > 0:
                    for v in range(n):
                        r = v
                        while parent[r] != r:
                            r = parent[r]
                        parent[v] = r
                    pos = [
                        i
                        for i, w in enumerate(ws)
                        if w > 0 and parent[us[i]] != parent[vs[i]]
                    ]
                    pos.sort(key=ws.__getitem__)
                    for i in pos:
                        u = us[i]
                        v = vs[i]
                        pu = parent[u]
                        pv = parent[v]
                        if pu == pv:
                            continue
                        while pu != u:
                            gp = parent[pu]
                            parent[u] = gp
                            u = gp
                            pu = parent[u]
                        while pv != v:
                            gp = parent[pv]
                            parent[v] = gp
                            v = gp
                            pv = parent[v]
                        if u == v:
                            continue
                        if u < v:
                            parent[v] = u
                        else:
                            parent[u] = v
                        total += ws[i]
                        rem -= 1
                        if rem == 0:
                            break
            else:
                order = list(range(m))
                order.sort(key=ws.__getitem__)
                for i in order:
                    u = us[i]
                    v = vs[i]
                    pu = parent[u]
                    pv = parent[v]
                    if pu == pv:
                        continue
                    while pu != u:
                        gp = parent[pu]
                        parent[u] = gp
                        u = gp
                        pu = parent[u]
                    while pv != v:
                        gp = parent[pv]
                        parent[v] = gp
                        v = gp
                        pv = parent[v]
                    if u == v:
                        continue
                    if u < v:
                        parent[v] = u
                    else:
                        parent[u] = v
                    total += ws[i]
                    rem -= 1
                    if rem == 0:
                        break

        ans = f"{total}\n".encode("ascii") if rem == 0 else b"-1\n"

    fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o666)
    os.write(fd, ans)
    os.close(fd)
    os._exit(0)


if __name__ == "__main__":
    solve()
