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

    with open(in_path, "rb") as f:
        header = f.readline()
        n_b, m_b = header.split()
        n = int(n_b)
        m = int(m_b)

        if n == 1:
            ans = "0\n"
        elif m < n - 1:
            ans = "-1\n"
        else:
            nums = list(map(int, f.read().split()))
            us = nums[0::3]
            vs = nums[1::3]
            ws = nums[2::3]

            max_w = max(ws)
            parent = list(range(n))
            rem = n - 1
            total = 0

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

            ans = f"{total}\n" if rem == 0 else "-1\n"

    with open(out_path, "w", encoding="ascii") as out:
        out.write(ans)


if __name__ == "__main__":
    solve()
