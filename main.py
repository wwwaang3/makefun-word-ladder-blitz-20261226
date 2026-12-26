import os

_Z256 = b"0" * 256
_TR = (b"",) * 97 + tuple(_Z256[: 97 + c] + b"1" + _Z256[98 + c :] for c in range(26))


def _mget(col, table, ch, int_=int, tr=_TR):
    m = table[ch]
    if m is None:
        m = int_(col.translate(tr[ch]), 2)
        table[ch] = m
    return m


def solve(data: bytes) -> bytes:
    out = []
    append = out.append
    find = data.find
    int_ = int
    tr = _TR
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
            n_m1 = n - 1
            e_bit = 1 << (n_m1 - (epos + 1 - w0) // stride)
            all_mask = (1 << n) - 1

            spos = find(b"\n" + s + b"\n", w0 - 1, w_end)
            if spos != -1:
                s_bit = 1 << (n_m1 - (spos + 1 - w0) // stride)
                f_vis = f_cur = s_bit
                f_sz = 1
                b_vis = b_cur = e_bit
                b_sz = 1
                dist = 0
            else:
                ms = [_mget(cols[p], masks[p], s[p]) for p in range(length)]
                pref = [0] * length
                acc = all_mask
                for p in range(length):
                    pref[p] = acc
                    acc &= ms[p]
                suf = all_mask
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
                rem = all_mask ^ my_vis
                nxt = 0

                if length == 5:
                    while cur:
                        lsb = cur & -cur; cur ^= lsb; idx = n - lsb.bit_length()
                        i0 = c0[idx]; m0 = k0[i0]
                        if m0 is None: m0 = int_(c0.translate(tr[i0]), 2); k0[i0] = m0
                        i1 = c1[idx]; m1 = k1[i1]
                        if m1 is None: m1 = int_(c1.translate(tr[i1]), 2); k1[i1] = m1
                        i2 = c2[idx]; m2 = k2[i2]
                        if m2 is None: m2 = int_(c2.translate(tr[i2]), 2); k2[i2] = m2
                        i3 = c3[idx]; m3 = k3[i3]
                        if m3 is None: m3 = int_(c3.translate(tr[i3]), 2); k3[i3] = m3
                        i4 = c4[idx]; m4 = k4[i4]
                        if m4 is None: m4 = int_(c4.translate(tr[i4]), 2); k4[i4] = m4
                        a01 = m0 & m1; a23 = m2 & m3
                        d = ((((a01 & (m2 | m3)) | (a23 & (m0 | m1))) & m4) | (a01 & a23)) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d; rem ^= d
                elif length == 6:
                    while cur:
                        lsb = cur & -cur; cur ^= lsb; idx = n - lsb.bit_length()
                        i0 = c0[idx]; m0 = k0[i0]
                        if m0 is None: m0 = int_(c0.translate(tr[i0]), 2); k0[i0] = m0
                        i1 = c1[idx]; m1 = k1[i1]
                        if m1 is None: m1 = int_(c1.translate(tr[i1]), 2); k1[i1] = m1
                        i2 = c2[idx]; m2 = k2[i2]
                        if m2 is None: m2 = int_(c2.translate(tr[i2]), 2); k2[i2] = m2
                        i3 = c3[idx]; m3 = k3[i3]
                        if m3 is None: m3 = int_(c3.translate(tr[i3]), 2); k3[i3] = m3
                        i4 = c4[idx]; m4 = k4[i4]
                        if m4 is None: m4 = int_(c4.translate(tr[i4]), 2); k4[i4] = m4
                        i5 = c5[idx]; m5 = k5[i5]
                        if m5 is None: m5 = int_(c5.translate(tr[i5]), 2); k5[i5] = m5
                        a01 = m0 & m1; la = a01 & m2; lm = a01 | (m2 & (m0 | m1))
                        a34 = m3 & m4; ra = a34 & m5; rm = a34 | (m5 & (m3 | m4))
                        d = ((la & rm) | (lm & ra)) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d; rem ^= d
                elif length == 4:
                    while cur:
                        lsb = cur & -cur; cur ^= lsb; idx = n - lsb.bit_length()
                        i0 = c0[idx]; m0 = k0[i0]
                        if m0 is None: m0 = int_(c0.translate(tr[i0]), 2); k0[i0] = m0
                        i1 = c1[idx]; m1 = k1[i1]
                        if m1 is None: m1 = int_(c1.translate(tr[i1]), 2); k1[i1] = m1
                        i2 = c2[idx]; m2 = k2[i2]
                        if m2 is None: m2 = int_(c2.translate(tr[i2]), 2); k2[i2] = m2
                        i3 = c3[idx]; m3 = k3[i3]
                        if m3 is None: m3 = int_(c3.translate(tr[i3]), 2); k3[i3] = m3
                        a01 = m0 & m1; a23 = m2 & m3
                        d = ((a01 & (m2 | m3)) | (a23 & (m0 | m1))) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d; rem ^= d
                elif length == 7:
                    while cur:
                        lsb = cur & -cur; cur ^= lsb; idx = n - lsb.bit_length()
                        i0 = c0[idx]; m0 = k0[i0]
                        if m0 is None: m0 = int_(c0.translate(tr[i0]), 2); k0[i0] = m0
                        i1 = c1[idx]; m1 = k1[i1]
                        if m1 is None: m1 = int_(c1.translate(tr[i1]), 2); k1[i1] = m1
                        i2 = c2[idx]; m2 = k2[i2]
                        if m2 is None: m2 = int_(c2.translate(tr[i2]), 2); k2[i2] = m2
                        i3 = c3[idx]; m3 = k3[i3]
                        if m3 is None: m3 = int_(c3.translate(tr[i3]), 2); k3[i3] = m3
                        i4 = c4[idx]; m4 = k4[i4]
                        if m4 is None: m4 = int_(c4.translate(tr[i4]), 2); k4[i4] = m4
                        i5 = c5[idx]; m5 = k5[i5]
                        if m5 is None: m5 = int_(c5.translate(tr[i5]), 2); k5[i5] = m5
                        i6 = c6[idx]; m6 = k6[i6]
                        if m6 is None: m6 = int_(c6.translate(tr[i6]), 2); k6[i6] = m6
                        a01 = m0 & m1; la = a01 & m2; lm = a01 | (m2 & (m0 | m1))
                        a34 = m3 & m4; a56 = m5 & m6
                        ra = a34 & a56; rm = (a34 & (m5 | m6)) | (a56 & (m3 | m4))
                        d = ((la & rm) | (lm & ra)) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d; rem ^= d
                elif length == 8:
                    while cur:
                        lsb = cur & -cur; cur ^= lsb; idx = n - lsb.bit_length()
                        i0 = c0[idx]; m0 = k0[i0]
                        if m0 is None: m0 = int_(c0.translate(tr[i0]), 2); k0[i0] = m0
                        i1 = c1[idx]; m1 = k1[i1]
                        if m1 is None: m1 = int_(c1.translate(tr[i1]), 2); k1[i1] = m1
                        i2 = c2[idx]; m2 = k2[i2]
                        if m2 is None: m2 = int_(c2.translate(tr[i2]), 2); k2[i2] = m2
                        i3 = c3[idx]; m3 = k3[i3]
                        if m3 is None: m3 = int_(c3.translate(tr[i3]), 2); k3[i3] = m3
                        i4 = c4[idx]; m4 = k4[i4]
                        if m4 is None: m4 = int_(c4.translate(tr[i4]), 2); k4[i4] = m4
                        i5 = c5[idx]; m5 = k5[i5]
                        if m5 is None: m5 = int_(c5.translate(tr[i5]), 2); k5[i5] = m5
                        i6 = c6[idx]; m6 = k6[i6]
                        if m6 is None: m6 = int_(c6.translate(tr[i6]), 2); k6[i6] = m6
                        i7 = c7[idx]; m7 = k7[i7]
                        if m7 is None: m7 = int_(c7.translate(tr[i7]), 2); k7[i7] = m7
                        a01 = m0 & m1; a23 = m2 & m3; a45 = m4 & m5; a67 = m6 & m7
                        la = a01 & a23; lm = (a01 & (m2 | m3)) | (a23 & (m0 | m1))
                        ra = a45 & a67; rm = (a45 & (m6 | m7)) | (a67 & (m4 | m5))
                        d = ((la & rm) | (lm & ra)) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d; rem ^= d
                elif length == 3:
                    while cur:
                        lsb = cur & -cur; cur ^= lsb; idx = n - lsb.bit_length()
                        i0 = c0[idx]; m0 = k0[i0]
                        if m0 is None: m0 = int_(c0.translate(tr[i0]), 2); k0[i0] = m0
                        i1 = c1[idx]; m1 = k1[i1]
                        if m1 is None: m1 = int_(c1.translate(tr[i1]), 2); k1[i1] = m1
                        i2 = c2[idx]; m2 = k2[i2]
                        if m2 is None: m2 = int_(c2.translate(tr[i2]), 2); k2[i2] = m2
                        d = ((m0 & m1) | (m2 & (m0 | m1))) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d; rem ^= d
                elif length == 9:
                    while cur:
                        lsb = cur & -cur; cur ^= lsb; idx = n - lsb.bit_length()
                        i0 = c0[idx]; m0 = k0[i0]
                        if m0 is None: m0 = int_(c0.translate(tr[i0]), 2); k0[i0] = m0
                        i1 = c1[idx]; m1 = k1[i1]
                        if m1 is None: m1 = int_(c1.translate(tr[i1]), 2); k1[i1] = m1
                        i2 = c2[idx]; m2 = k2[i2]
                        if m2 is None: m2 = int_(c2.translate(tr[i2]), 2); k2[i2] = m2
                        i3 = c3[idx]; m3 = k3[i3]
                        if m3 is None: m3 = int_(c3.translate(tr[i3]), 2); k3[i3] = m3
                        i4 = c4[idx]; m4 = k4[i4]
                        if m4 is None: m4 = int_(c4.translate(tr[i4]), 2); k4[i4] = m4
                        i5 = c5[idx]; m5 = k5[i5]
                        if m5 is None: m5 = int_(c5.translate(tr[i5]), 2); k5[i5] = m5
                        i6 = c6[idx]; m6 = k6[i6]
                        if m6 is None: m6 = int_(c6.translate(tr[i6]), 2); k6[i6] = m6
                        i7 = c7[idx]; m7 = k7[i7]
                        if m7 is None: m7 = int_(c7.translate(tr[i7]), 2); k7[i7] = m7
                        i8 = c8[idx]; m8 = k8[i8]
                        if m8 is None: m8 = int_(c8.translate(tr[i8]), 2); k8[i8] = m8
                        a01 = m0 & m1; a23 = m2 & m3; a45 = m4 & m5; a67 = m6 & m7
                        la = a01 & a23; lm = (a01 & (m2 | m3)) | (a23 & (m0 | m1))
                        ra = a45 & a67; rm = (a45 & (m6 | m7)) | (a67 & (m4 | m5))
                        l8a = la & ra; l8m = (la & rm) | (lm & ra)
                        d = ((l8m & m8) | l8a) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d; rem ^= d
                elif length == 10:
                    while cur:
                        lsb = cur & -cur; cur ^= lsb; idx = n - lsb.bit_length()
                        i0 = c0[idx]; m0 = k0[i0]
                        if m0 is None: m0 = int_(c0.translate(tr[i0]), 2); k0[i0] = m0
                        i1 = c1[idx]; m1 = k1[i1]
                        if m1 is None: m1 = int_(c1.translate(tr[i1]), 2); k1[i1] = m1
                        i2 = c2[idx]; m2 = k2[i2]
                        if m2 is None: m2 = int_(c2.translate(tr[i2]), 2); k2[i2] = m2
                        i3 = c3[idx]; m3 = k3[i3]
                        if m3 is None: m3 = int_(c3.translate(tr[i3]), 2); k3[i3] = m3
                        i4 = c4[idx]; m4 = k4[i4]
                        if m4 is None: m4 = int_(c4.translate(tr[i4]), 2); k4[i4] = m4
                        i5 = c5[idx]; m5 = k5[i5]
                        if m5 is None: m5 = int_(c5.translate(tr[i5]), 2); k5[i5] = m5
                        i6 = c6[idx]; m6 = k6[i6]
                        if m6 is None: m6 = int_(c6.translate(tr[i6]), 2); k6[i6] = m6
                        i7 = c7[idx]; m7 = k7[i7]
                        if m7 is None: m7 = int_(c7.translate(tr[i7]), 2); k7[i7] = m7
                        i8 = c8[idx]; m8 = k8[i8]
                        if m8 is None: m8 = int_(c8.translate(tr[i8]), 2); k8[i8] = m8
                        i9 = c9[idx]; m9 = k9[i9]
                        if m9 is None: m9 = int_(c9.translate(tr[i9]), 2); k9[i9] = m9
                        a01 = m0 & m1; a23 = m2 & m3; a45 = m4 & m5; a67 = m6 & m7; a89 = m8 & m9
                        la = a01 & a23; lm = (a01 & (m2 | m3)) | (a23 & (m0 | m1))
                        ra = a45 & a67; rm = (a45 & (m6 | m7)) | (a67 & (m4 | m5))
                        l8a = la & ra; l8m = (la & rm) | (lm & ra)
                        d = ((l8a & (m8 | m9)) | (l8m & a89)) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d; rem ^= d
                elif length == 2:
                    while cur:
                        lsb = cur & -cur; cur ^= lsb; idx = n - lsb.bit_length()
                        i0 = c0[idx]; m0 = k0[i0]
                        if m0 is None: m0 = int_(c0.translate(tr[i0]), 2); k0[i0] = m0
                        i1 = c1[idx]; m1 = k1[i1]
                        if m1 is None: m1 = int_(c1.translate(tr[i1]), 2); k1[i1] = m1
                        d = (m0 | m1) & rem
                        if d:
                            if d & oth_cur: ans = dist; break
                            nxt |= d; rem ^= d
                else:
                    while cur:
                        lsb = cur & -cur; cur ^= lsb; idx = n - lsb.bit_length()
                        acc = rem
                        for p in range(length):
                            pref[p] = acc
                            m = _mget(cols[p], masks[p], cols[p][idx])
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
                            nxt |= d; rem ^= d

                if ans != -1:
                    break
                if go_f:
                    f_cur = nxt; f_vis |= nxt; f_sz = nxt.bit_count()
                else:
                    b_cur = nxt; b_vis |= nxt; b_sz = nxt.bit_count()

            append(str(ans).encode())
    return b"\n".join(out) + b"\n"


def main() -> None:
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    for name in os.listdir(in_dir):
        if name.endswith(".in"):
            with open(os.path.join(in_dir, name), "rb") as f:
                data = f.read()
            with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
                f.write(solve(data))


if __name__ == "__main__":
    main()
