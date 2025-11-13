def rle_encode(data: bytes):
    if not data: 
        return []
    out, last, run = [], data[0], 1
    for b in data[1:]:
        if b == last and run < 0xFFFFFFFF:
            run += 1
        else:
            out.append((last, run))
            last, run = b, 1
    out.append((last, run))
    return out

def rle_decode(pairs):
    out = bytearray()
    for sym, cnt in pairs:
        out.extend([sym] * cnt)
    return bytes(out)
