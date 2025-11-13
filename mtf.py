def qual_delta_encode(q):
    if not q: 
        return []
    out = [q[0] & 0x7F]
    for i in range(1, len(q)):
        d = q[i] - q[i-1]
        out.append((d + 127) & 0xFF)
    return out

def qual_delta_decode(v):
    if not v: 
        return []
    out = [v[0] & 0x7F]
    for i in range(1, len(v)):
        d = v[i] - 127
        out.append(out[-1] + d)
    return out

def mtf_encode(data: bytes, alphabet=None):
    alpha = list(alphabet) if alphabet else sorted(set(data))
    out = []
    for b in data:
        i = alpha.index(b)
        out.append(i)
        if i != 0:
            alpha.pop(i)
            alpha.insert(0, b)
    return out

def mtf_decode(idxs, alphabet):
    alpha = list(alphabet)
    out = bytearray()
    for i in idxs:
        b = alpha[i]
        out.append(b)
        if i != 0:
            alpha.pop(i)
            alpha.insert(0, b)
    return bytes(out)
