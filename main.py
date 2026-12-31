import os

_Z256 = b"0" * 256
_TR = (b"",) * 97 + tuple(_Z256[: 97 + c] + b"1" + _Z256[98 + c :] for c in range(26))
_RC3 = {}
_RC4 = {}


def solve(data: bytes) -> bytes:
    out = []
    append = out.append
    find = data.find
    int_ = int
    tr = _TR
    rc3 = _RC3
    rc4 = _RC4
    total_len = len(data)
    pos = 0

    while pos < total_len:
        nl = find(b"\n", pos)
        t_cases = int_(data[pos:nl])
        pos = nl + 1

        for _ in range(t_cases):
            nl = find(b"\n", pos)
            line = data[pos:nl]
            sp1 = line.find(b" ")
            sp2 = line.find(b" ", sp1 + 1)
            s = line[:sp1]
            e = line[sp1 + 1 : sp2]
            n = int_(line[sp2 + 1 :])
            w0 = nl + 1
            length = sp1
            stride = length + 1
            w_end = w0 + n * stride
            pos = w_end

            if s == e:
                append(b"0")
                continue

            epos = find(b"\n" + e + b"\n", w0 - 1, w_end)
            if epos == -1:
                append(b"-1")
                continue

            if length == 1:
                append(b"1")
                continue

            diffs = 0
            d1 = d2 = -1
            for p in range(length):
                if s[p] != e[p]:
                    diffs += 1
                    if diffs == 1:
                        d1 = p
                    elif diffs == 2:
                        d2 = p
                    else:
                        break
            if diffs == 1:
                append(b"1")
                continue
            if diffs == 2:
                if find(b"\n" + s[:d1] + e[d1 : d1 + 1] + s[d1 + 1 :] + b"\n", w0 - 1, w_end) != -1:
                    append(b"2")
                    continue
                if find(b"\n" + s[:d2] + e[d2 : d2 + 1] + s[d2 + 1 :] + b"\n", w0 - 1, w_end) != -1:
                    append(b"2")
                    continue

            cols = [data[w0 + p : w_end : stride] for p in range(length)]
            masks = [[None] * 123 for _ in range(length)]
            e_idx = (epos + 1 - w0) // stride
            spos = find(b"\n" + s + b"\n", w0 - 1, w_end)

            if length <= 7:
                rc = rc3.get(n)
                if rc is None:
                    m1 = int_(b"1" * n, 8)
                    rc = rc3[n] = (m1 * 4, tuple(m1 * max(0, 5 - k) for k in range(8)))
                mm, bases = rc
                base = bases[length]
                e_bit = 1 << ((n - 1 - e_idx) * 3 + 2)
                if spos != -1:
                    f_vis = f_cur = 1 << ((n - 1 - (spos + 1 - w0) // stride) * 3 + 2)
                    f_sz = 1
                    b_vis = b_cur = e_bit
                    b_sz = 1
                    dist = 0
                else:
                    tot = base
                    for p in range(length):
                        ch = s[p]
                        m = int_(cols[p].translate(tr[ch]), 8)
                        masks[p][ch] = m
                        tot += m
                    if length == 6:
                        nxt = (tot & (tot << 2)) & mm
                    elif length == 7:
                        nxt = (tot & (tot << 1)) & mm
                    else:
                        nxt = tot & mm
                    if not nxt:
                        append(b"-1")
                        continue
                    if nxt & e_bit:
                        append(b"1")
                        continue
                    f_vis = f_cur = nxt
                    f_sz = nxt.bit_count()
                    b_vis = b_cur = e_bit
                    b_sz = 1
                    dist = 1
            elif length <= 10:
                rc = rc4.get(n)
                if rc is None:
                    m1 = int_(b"1" * n, 16)
                    rc = rc4[n] = (m1 * 8, tuple(m1 * max(0, 9 - k) for k in range(11)))
                mm, bases = rc
                base = bases[length]
                e_bit = 1 << ((n - 1 - e_idx) * 4 + 3)
                if spos != -1:
                    f_vis = f_cur = 1 << ((n - 1 - (spos + 1 - w0) // stride) * 4 + 3)
                    f_sz = 1
                    b_vis = b_cur = e_bit
                    b_sz = 1
                    dist = 0
                else:
                    tot = base
                    for p in range(length):
                        ch = s[p]
                        m = int_(cols[p].translate(tr[ch]), 16)
                        masks[p][ch] = m
                        tot += m
                    nxt = (tot & (tot << 3) & mm) if length == 10 else (tot & mm)
                    if not nxt:
                        append(b"-1")
                        continue
                    if nxt & e_bit:
                        append(b"1")
                        continue
                    f_vis = f_cur = nxt
                    f_sz = nxt.bit_count()
                    b_vis = b_cur = e_bit
                    b_sz = 1
                    dist = 1
            else:
                mm = (1 << n) - 1
                e_bit = 1 << (n - 1 - e_idx)
                if spos != -1:
                    f_vis = f_cur = 1 << (n - 1 - (spos + 1 - w0) // stride)
                    f_sz = 1
                    b_vis = b_cur = e_bit
                    b_sz = 1
                    dist = 0
                else:
                    ms = [0] * length
                    pref = [0] * length
                    acc = mm
                    for p in range(length):
                        ch = s[p]
                        m = int_(cols[p].translate(tr[ch]), 2)
                        masks[p][ch] = m
                        ms[p] = m
                        pref[p] = acc
                        acc &= m
                    suf = mm
                    nxt = 0
                    for p in range(length - 1, -1, -1):
                        nxt |= pref[p] & suf
                        suf &= ms[p]
                    if not nxt:
                        append(b"-1")
                        continue
                    if nxt & e_bit:
                        append(b"1")
                        continue
                    f_vis = f_cur = nxt
                    f_sz = nxt.bit_count()
                    b_vis = b_cur = e_bit
                    b_sz = 1
                    dist = 1

            ans = -1
            if length == 5:
                c0, c1, c2, c3, c4 = cols
                k0, k1, k2, k3, k4 = masks
            elif length == 6:
                c0, c1, c2, c3, c4, c5 = cols
                k0, k1, k2, k3, k4, k5 = masks
            elif length == 4:
                c0, c1, c2, c3 = cols
                k0, k1, k2, k3 = masks
            elif length == 7:
                c0, c1, c2, c3, c4, c5, c6 = cols
                k0, k1, k2, k3, k4, k5, k6 = masks
            elif length == 8:
                c0, c1, c2, c3, c4, c5, c6, c7 = cols
                k0, k1, k2, k3, k4, k5, k6, k7 = masks
            elif length == 3:
                c0, c1, c2 = cols
                k0, k1, k2 = masks
            elif length == 9:
                c0, c1, c2, c3, c4, c5, c6, c7, c8 = cols
                k0, k1, k2, k3, k4, k5, k6, k7, k8 = masks
            elif length == 10:
                c0, c1, c2, c3, c4, c5, c6, c7, c8, c9 = cols
                k0, k1, k2, k3, k4, k5, k6, k7, k8, k9 = masks
            elif length == 2:
                c0, c1 = cols
                k0, k1 = masks
            else:
                pref = [0] * length
                ms = [0] * length

            while f_cur and b_cur:
                dist += 1
                if f_sz <= b_sz:
                    cur = f_cur; my_vis = f_vis; oth_cur = b_cur; go_f = True
                else:
                    cur = b_cur; my_vis = b_vis; oth_cur = f_cur; go_f = False
                rem = mm ^ my_vis
                nxt = 0

                if length == 5:
                    while cur:
                        bl = cur.bit_length(); cur ^= 1 << (bl - 1); idx = n - bl // 3
                        i = c0[idx]; m0 = k0[i]
                        if m0 is None: m0 = int_(c0.translate(tr[i]), 8); k0[i] = m0
                        i = c1[idx]; m1_ = k1[i]
                        if m1_ is None: m1_ = int_(c1.translate(tr[i]), 8); k1[i] = m1_
                        i = c2[idx]; m2 = k2[i]
                        if m2 is None: m2 = int_(c2.translate(tr[i]), 8); k2[i] = m2
                        i = c3[idx]; m3 = k3[i]
                        if m3 is None: m3 = int_(c3.translate(tr[i]), 8); k3[i] = m3
                        i = c4[idx]; m4 = k4[i]
                        if m4 is None: m4 = int_(c4.translate(tr[i]), 8); k4[i] = m4
                        d = (m0 + m1_ + m2 + m3 + m4) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d
                elif length == 6:
                    while cur:
                        bl = cur.bit_length(); cur ^= 1 << (bl - 1); idx = n - bl // 3
                        i = c0[idx]; m0 = k0[i]
                        if m0 is None: m0 = int_(c0.translate(tr[i]), 8); k0[i] = m0
                        i = c1[idx]; m1_ = k1[i]
                        if m1_ is None: m1_ = int_(c1.translate(tr[i]), 8); k1[i] = m1_
                        i = c2[idx]; m2 = k2[i]
                        if m2 is None: m2 = int_(c2.translate(tr[i]), 8); k2[i] = m2
                        i = c3[idx]; m3 = k3[i]
                        if m3 is None: m3 = int_(c3.translate(tr[i]), 8); k3[i] = m3
                        i = c4[idx]; m4 = k4[i]
                        if m4 is None: m4 = int_(c4.translate(tr[i]), 8); k4[i] = m4
                        i = c5[idx]; m5 = k5[i]
                        if m5 is None: m5 = int_(c5.translate(tr[i]), 8); k5[i] = m5
                        s_ = m0 + m1_ + m2 + m3 + m4 + m5
                        d = (s_ & (s_ << 2)) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d
                elif length == 4:
                    while cur:
                        bl = cur.bit_length(); cur ^= 1 << (bl - 1); idx = n - bl // 3
                        i = c0[idx]; m0 = k0[i]
                        if m0 is None: m0 = int_(c0.translate(tr[i]), 8); k0[i] = m0
                        i = c1[idx]; m1_ = k1[i]
                        if m1_ is None: m1_ = int_(c1.translate(tr[i]), 8); k1[i] = m1_
                        i = c2[idx]; m2 = k2[i]
                        if m2 is None: m2 = int_(c2.translate(tr[i]), 8); k2[i] = m2
                        i = c3[idx]; m3 = k3[i]
                        if m3 is None: m3 = int_(c3.translate(tr[i]), 8); k3[i] = m3
                        d = (base + m0 + m1_ + m2 + m3) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d
                elif length == 7:
                    while cur:
                        bl = cur.bit_length(); cur ^= 1 << (bl - 1); idx = n - bl // 3
                        i = c0[idx]; m0 = k0[i]
                        if m0 is None: m0 = int_(c0.translate(tr[i]), 8); k0[i] = m0
                        i = c1[idx]; m1_ = k1[i]
                        if m1_ is None: m1_ = int_(c1.translate(tr[i]), 8); k1[i] = m1_
                        i = c2[idx]; m2 = k2[i]
                        if m2 is None: m2 = int_(c2.translate(tr[i]), 8); k2[i] = m2
                        i = c3[idx]; m3 = k3[i]
                        if m3 is None: m3 = int_(c3.translate(tr[i]), 8); k3[i] = m3
                        i = c4[idx]; m4 = k4[i]
                        if m4 is None: m4 = int_(c4.translate(tr[i]), 8); k4[i] = m4
                        i = c5[idx]; m5 = k5[i]
                        if m5 is None: m5 = int_(c5.translate(tr[i]), 8); k5[i] = m5
                        i = c6[idx]; m6 = k6[i]
                        if m6 is None: m6 = int_(c6.translate(tr[i]), 8); k6[i] = m6
                        s_ = m0 + m1_ + m2 + m3 + m4 + m5 + m6
                        d = (s_ & (s_ << 1)) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d
                elif length == 8:
                    while cur:
                        bl = cur.bit_length(); cur ^= 1 << (bl - 1); idx = n - (bl >> 2)
                        i = c0[idx]; m0 = k0[i]
                        if m0 is None: m0 = int_(c0.translate(tr[i]), 16); k0[i] = m0
                        i = c1[idx]; m1_ = k1[i]
                        if m1_ is None: m1_ = int_(c1.translate(tr[i]), 16); k1[i] = m1_
                        i = c2[idx]; m2 = k2[i]
                        if m2 is None: m2 = int_(c2.translate(tr[i]), 16); k2[i] = m2
                        i = c3[idx]; m3 = k3[i]
                        if m3 is None: m3 = int_(c3.translate(tr[i]), 16); k3[i] = m3
                        i = c4[idx]; m4 = k4[i]
                        if m4 is None: m4 = int_(c4.translate(tr[i]), 16); k4[i] = m4
                        i = c5[idx]; m5 = k5[i]
                        if m5 is None: m5 = int_(c5.translate(tr[i]), 16); k5[i] = m5
                        i = c6[idx]; m6 = k6[i]
                        if m6 is None: m6 = int_(c6.translate(tr[i]), 16); k6[i] = m6
                        i = c7[idx]; m7 = k7[i]
                        if m7 is None: m7 = int_(c7.translate(tr[i]), 16); k7[i] = m7
                        d = (base + m0 + m1_ + m2 + m3 + m4 + m5 + m6 + m7) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d
                elif length == 3:
                    while cur:
                        bl = cur.bit_length(); cur ^= 1 << (bl - 1); idx = n - bl // 3
                        i = c0[idx]; m0 = k0[i]
                        if m0 is None: m0 = int_(c0.translate(tr[i]), 8); k0[i] = m0
                        i = c1[idx]; m1_ = k1[i]
                        if m1_ is None: m1_ = int_(c1.translate(tr[i]), 8); k1[i] = m1_
                        i = c2[idx]; m2 = k2[i]
                        if m2 is None: m2 = int_(c2.translate(tr[i]), 8); k2[i] = m2
                        d = (base + m0 + m1_ + m2) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d
                elif length == 9:
                    while cur:
                        bl = cur.bit_length(); cur ^= 1 << (bl - 1); idx = n - (bl >> 2)
                        i = c0[idx]; m0 = k0[i]
                        if m0 is None: m0 = int_(c0.translate(tr[i]), 16); k0[i] = m0
                        i = c1[idx]; m1_ = k1[i]
                        if m1_ is None: m1_ = int_(c1.translate(tr[i]), 16); k1[i] = m1_
                        i = c2[idx]; m2 = k2[i]
                        if m2 is None: m2 = int_(c2.translate(tr[i]), 16); k2[i] = m2
                        i = c3[idx]; m3 = k3[i]
                        if m3 is None: m3 = int_(c3.translate(tr[i]), 16); k3[i] = m3
                        i = c4[idx]; m4 = k4[i]
                        if m4 is None: m4 = int_(c4.translate(tr[i]), 16); k4[i] = m4
                        i = c5[idx]; m5 = k5[i]
                        if m5 is None: m5 = int_(c5.translate(tr[i]), 16); k5[i] = m5
                        i = c6[idx]; m6 = k6[i]
                        if m6 is None: m6 = int_(c6.translate(tr[i]), 16); k6[i] = m6
                        i = c7[idx]; m7 = k7[i]
                        if m7 is None: m7 = int_(c7.translate(tr[i]), 16); k7[i] = m7
                        i = c8[idx]; m8_ = k8[i]
                        if m8_ is None: m8_ = int_(c8.translate(tr[i]), 16); k8[i] = m8_
                        d = (m0 + m1_ + m2 + m3 + m4 + m5 + m6 + m7 + m8_) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d
                elif length == 10:
                    while cur:
                        bl = cur.bit_length(); cur ^= 1 << (bl - 1); idx = n - (bl >> 2)
                        i = c0[idx]; m0 = k0[i]
                        if m0 is None: m0 = int_(c0.translate(tr[i]), 16); k0[i] = m0
                        i = c1[idx]; m1_ = k1[i]
                        if m1_ is None: m1_ = int_(c1.translate(tr[i]), 16); k1[i] = m1_
                        i = c2[idx]; m2 = k2[i]
                        if m2 is None: m2 = int_(c2.translate(tr[i]), 16); k2[i] = m2
                        i = c3[idx]; m3 = k3[i]
                        if m3 is None: m3 = int_(c3.translate(tr[i]), 16); k3[i] = m3
                        i = c4[idx]; m4 = k4[i]
                        if m4 is None: m4 = int_(c4.translate(tr[i]), 16); k4[i] = m4
                        i = c5[idx]; m5 = k5[i]
                        if m5 is None: m5 = int_(c5.translate(tr[i]), 16); k5[i] = m5
                        i = c6[idx]; m6 = k6[i]
                        if m6 is None: m6 = int_(c6.translate(tr[i]), 16); k6[i] = m6
                        i = c7[idx]; m7 = k7[i]
                        if m7 is None: m7 = int_(c7.translate(tr[i]), 16); k7[i] = m7
                        i = c8[idx]; m8_ = k8[i]
                        if m8_ is None: m8_ = int_(c8.translate(tr[i]), 16); k8[i] = m8_
                        i = c9[idx]; m9 = k9[i]
                        if m9 is None: m9 = int_(c9.translate(tr[i]), 16); k9[i] = m9
                        s_ = m0 + m1_ + m2 + m3 + m4 + m5 + m6 + m7 + m8_ + m9
                        d = (s_ & (s_ << 3)) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d
                elif length == 2:
                    while cur:
                        bl = cur.bit_length(); cur ^= 1 << (bl - 1); idx = n - bl // 3
                        i = c0[idx]; m0 = k0[i]
                        if m0 is None: m0 = int_(c0.translate(tr[i]), 8); k0[i] = m0
                        i = c1[idx]; m1_ = k1[i]
                        if m1_ is None: m1_ = int_(c1.translate(tr[i]), 8); k1[i] = m1_
                        d = (base + m0 + m1_) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d
                else:
                    while cur:
                        bl = cur.bit_length(); cur ^= 1 << (bl - 1); idx = n - bl
                        acc = rem
                        for p in range(length):
                            pref[p] = acc
                            cp = cols[p]
                            ch = cp[idx]
                            kp = masks[p]
                            m = kp[ch]
                            if m is None:
                                m = int_(cp.translate(tr[ch]), 2)
                                kp[ch] = m
                            ms[p] = m
                            acc &= m
                        suf = rem
                        d = 0
                        for p in range(length - 1, -1, -1):
                            d |= pref[p] & suf
                            suf &= ms[p]
                            if not suf:
                                break
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d

                if ans != -1:
                    break
                if go_f:
                    f_cur = nxt; f_vis |= nxt; f_sz = nxt.bit_count()
                else:
                    b_cur = nxt; b_vis |= nxt; b_sz = nxt.bit_count()

            append(str(ans).encode())
    return b"\n".join(out) + b"\n"


def main() -> None:
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    for name in os.listdir(in_dir):
        if name.endswith(".in"):
            fd = os.open(f"{in_dir}/{name}", os.O_RDONLY)
            sz = os.fstat(fd).st_size
            data = os.read(fd, sz)
            while len(data) < sz:
                chunk = os.read(fd, sz - len(data))
                if not chunk:
                    break
                data += chunk
            os.close(fd)
            res = solve(data)
            fd = os.open(f"{out_dir}/{name[:-3]}.out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
            os.write(fd, res)
            os.close(fd)


if __name__ == "__main__":
    main()
