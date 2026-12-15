import gc

try:
    import posix as _os

    _IS_POSIX = True
except ImportError:
    import os as _os

    _IS_POSIX = False


def solve() -> None:
    gc.disable()
    if _IS_POSIX:
        in_dir_b = _os.environ.get(b"MAKEFUN_INPUT_DIR", b"/input")
        out_dir_b = _os.environ.get(b"MAKEFUN_OUTPUT_DIR", b"/output")
        in_name_b = None
        for name in _os.listdir(in_dir_b):
            if name.endswith(b".in"):
                in_name_b = name
                break
        if in_name_b is None:
            return
        in_path = in_dir_b + b"/" + in_name_b
        out_path = out_dir_b + b"/" + in_name_b[:-3] + b".out"
    else:
        in_dir = _os.environ.get("MAKEFUN_INPUT_DIR", "/input")
        out_dir = _os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        in_name = None
        for name in _os.listdir(in_dir):
            if name.endswith(".in"):
                in_name = name
                break
        if in_name is None:
            return
        in_path = f"{in_dir}/{in_name}"
        out_path = f"{out_dir}/{in_name[:-3]}.out"

    fd = _os.open(in_path, _os.O_RDONLY)
    raw = _os.read(fd, _os.fstat(fd).st_size)
    _os.close(fd)

    nl = raw.find(b"\n")
    n_b, m_b = raw[:nl].split()
    n = int(n_b)
    m = int(m_b)

    if n == 1:
        ans = b"0\n"
    elif m < n - 1:
        ans = b"-1\n"
    elif m > n * 16:
        # Dense fast-path: byte-level pre-filtering + C bytes.find for single heavy vertex
        raw_len = len(raw)
        step_b = max(1, (raw_len - nl - 1) // 256)
        sample = []
        pos = nl
        for _ in range(256):
            pos = raw.find(b"\n", pos)
            if pos == -1 or pos + 1 >= raw_len:
                break
            nxt = raw.find(b"\n", pos + 1)
            if nxt == -1:
                nxt = raw_len
            sp = raw.rfind(b" ", pos, nxt)
            if sp != -1:
                sample.append(int(raw[sp + 1 : nxt]))
            pos += step_b
        sample.sort()
        k = min(len(sample) - 1, max(2, (len(sample) * n * 4) // m))
        pivot = sample[k]
        p_bytes = str(pivot).encode("ascii")
        p_len = len(p_bytes)
        max_short = 2 * len(str(n - 1)) + 2 + p_len
        neg_p = -p_len - 1

        light_edges = []
        _int = int
        _len = len
        for line in raw[nl + 1 :].splitlines():
            if _len(line) < max_short or line[neg_p] == 32:
                sp = line.rfind(b" ")
                w_len = _len(line) - sp - 1
                if w_len < p_len or (w_len == p_len and line[sp + 1 :] <= p_bytes):
                    sp1 = line.find(b" ")
                    light_edges.append((_int(line[sp + 1 :]), _int(line[:sp1]), _int(line[sp1 + 1 : sp])))

        light_edges.sort()
        parent = list(range(n))
        rem = n - 1
        total = 0
        for w, u, v in light_edges:
            pu = parent[u]
            pv = parent[v]
            if pu == pv:
                continue
            while (gp := parent[pu]) != pu:
                parent[u] = gp
                u = pu
                pu = gp
            while (gp := parent[pv]) != pv:
                parent[v] = gp
                v = pv
                pv = gp
            if pu != pv:
                if pu < pv:
                    parent[pv] = pu
                else:
                    parent[pu] = pv
                total += w
                rem -= 1
                if not rem:
                    break

        if rem > 0:
            for v in range(n):
                r = v
                while parent[r] != r:
                    r = parent[r]
                parent[v] = r

            done_rem1 = False
            if rem == 1:
                r0 = parent[0]
                c0 = parent.count(r0)
                if c0 == 1 or c0 == n - 1:
                    done_rem1 = True
                    if c0 == 1:
                        iso = 0
                    else:
                        iso = 1
                        while parent[iso] == r0:
                            iso += 1
                    xb = str(iso).encode("ascii")
                    pat1 = b"\n" + xb + b" "
                    pat2 = b" " + xb + b" "
                    l1 = _len(pat1)
                    l2 = _len(pat2)
                    best = 1 << 62

                    p_idx = raw.find(pat1, nl)
                    while p_idx != -1:
                        eol = raw.find(b"\n", p_idx + l1)
                        if eol == -1:
                            eol = raw_len
                        sp2 = raw.find(b" ", p_idx + l1, eol)
                        if raw[p_idx + l1 : sp2] != xb:
                            w = _int(raw[sp2 + 1 : eol])
                            if w < best:
                                best = w
                        p_idx = raw.find(pat1, eol)

                    p_idx = raw.find(pat2, nl)
                    while p_idx != -1:
                        eol = raw.find(b"\n", p_idx + l2)
                        if eol == -1:
                            eol = raw_len
                        sol = raw.rfind(b"\n", nl, p_idx)
                        if raw[sol + 1 : p_idx] != xb:
                            w = _int(raw[p_idx + l2 : eol])
                            if w < best:
                                best = w
                        p_idx = raw.find(pat2, eol)

                    if best < (1 << 62):
                        total += best
                        rem = 0

            if not done_rem1:
                heavy_edges = []
                for line in raw[nl + 1 :].splitlines():
                    sp = line.rfind(b" ")
                    w_len = _len(line) - sp - 1
                    if w_len > p_len or (w_len == p_len and line[sp + 1 :] > p_bytes):
                        sp1 = line.find(b" ")
                        u = _int(line[:sp1])
                        v = _int(line[sp1 + 1 : sp])
                        if parent[u] != parent[v]:
                            heavy_edges.append((_int(line[sp + 1 :]), u, v))
                heavy_edges.sort()
                for w, u, v in heavy_edges:
                    pu = parent[u]
                    pv = parent[v]
                    if pu == pv:
                        continue
                    while (gp := parent[pu]) != pu:
                        parent[u] = gp
                        u = pu
                        pu = gp
                    while (gp := parent[pv]) != pv:
                        parent[v] = gp
                        v = pv
                        pv = gp
                    if pu != pv:
                        if pu < pv:
                            parent[pv] = pu
                        else:
                            parent[pu] = pv
                        total += w
                        rem -= 1
                        if not rem:
                            break

        ans = f"{total}\n".encode("ascii") if rem == 0 else b"-1\n"
    else:
        toks = raw[nl + 1 :].split()
        us = list(map(int, toks[0::3]))
        vs = list(map(int, toks[1::3]))
        ws_b = toks[2::3]
        ans = None

        if len(raw) < m * 16:
            # Small-weight bytes-bucket path: avoid int() conversion on weights
            bmap = {
                b"0": [],
                b"1": [],
                b"2": [],
                b"3": [],
                b"4": [],
                b"5": [],
                b"6": [],
                b"7": [],
                b"8": [],
                b"9": [],
                b"10": [],
                b"11": [],
                b"12": [],
                b"13": [],
                b"14": [],
                b"15": [],
                b"16": [],
            }
            bget = bmap.get
            ok_small = True
            for i, wb in enumerate(ws_b):
                b = bget(wb)
                if b is None:
                    ok_small = False
                    break
                b.append(i)
            if ok_small:
                parent = list(range(n))
                rem = n - 1
                total = 0
                for w, bucket in enumerate(bmap.values()):
                    if not bucket:
                        continue
                    prev_rem = rem
                    for i in bucket:
                        u = us[i]
                        v = vs[i]
                        pu = parent[u]
                        pv = parent[v]
                        if pu == pv:
                            continue
                        while (gp := parent[pu]) != pu:
                            parent[u] = gp
                            u = pu
                            pu = gp
                        while (gp := parent[pv]) != pv:
                            parent[v] = gp
                            v = pv
                            pv = gp
                        if pu != pv:
                            if pu < pv:
                                parent[pv] = pu
                            else:
                                parent[pu] = pv
                            rem -= 1
                            if not rem:
                                break
                    total += w * (prev_rem - rem)
                    if not rem:
                        break
                ans = f"{total}\n".encode("ascii") if rem == 0 else b"-1\n"

        if ans is None:
            if ws_b.count(b"0") > (m >> 2):
                # Zero-heavy path: union 0-weight edges first, parse int(w) only for cross-component edges
                parent = list(range(n))
                rem = n - 1
                total = 0
                for i, wb in enumerate(ws_b):
                    if wb != b"0":
                        continue
                    u = us[i]
                    v = vs[i]
                    pu = parent[u]
                    pv = parent[v]
                    if pu == pv:
                        continue
                    while (gp := parent[pu]) != pu:
                        parent[u] = gp
                        u = pu
                        pu = gp
                    while (gp := parent[pv]) != pv:
                        parent[v] = gp
                        v = pv
                        pv = gp
                    if pu != pv:
                        if pu < pv:
                            parent[pv] = pu
                        else:
                            parent[pu] = pv
                        rem -= 1
                        if not rem:
                            break
                if rem > 0:
                    for v in range(n):
                        r = v
                        while parent[r] != r:
                            r = parent[r]
                        parent[v] = r
                    _int = int
                    pos = [
                        (_int(wb), us[i], vs[i])
                        for i, wb in enumerate(ws_b)
                        if wb != b"0" and parent[us[i]] != parent[vs[i]]
                    ]
                    pos.sort()
                    for w, u, v in pos:
                        pu = parent[u]
                        pv = parent[v]
                        if pu == pv:
                            continue
                        while (gp := parent[pu]) != pu:
                            parent[u] = gp
                            u = pu
                            pu = gp
                        while (gp := parent[pv]) != pv:
                            parent[v] = gp
                            v = pv
                            pv = gp
                        if pu != pv:
                            if pu < pv:
                                parent[pv] = pu
                            else:
                                parent[pu] = pv
                            total += w
                            rem -= 1
                            if not rem:
                                break
                ans = f"{total}\n".encode("ascii") if rem == 0 else b"-1\n"
            elif len({*us, *vs}) < n:
                # Isolated-vertex early exit before parsing weights
                ans = b"-1\n"
            else:
                ws = list(map(int, ws_b))
                parent = list(range(n))
                rem = n - 1
                total = 0
                for i in sorted(range(m), key=ws.__getitem__):
                    u = us[i]
                    v = vs[i]
                    pu = parent[u]
                    pv = parent[v]
                    if pu == pv:
                        continue
                    while (gp := parent[pu]) != pu:
                        parent[u] = gp
                        u = pu
                        pu = gp
                    while (gp := parent[pv]) != pv:
                        parent[v] = gp
                        v = pv
                        pv = gp
                    if pu != pv:
                        if pu < pv:
                            parent[pv] = pu
                        else:
                            parent[pu] = pv
                        total += ws[i]
                        rem -= 1
                        if not rem:
                            break
                ans = f"{total}\n".encode("ascii") if rem == 0 else b"-1\n"

    fd = _os.open(out_path, _os.O_WRONLY | _os.O_CREAT | _os.O_TRUNC, 0o666)
    _os.write(fd, ans)
    _os.close(fd)
    _os._exit(0)


if __name__ == "__main__":
    solve()
