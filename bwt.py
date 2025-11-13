SENTINEL = 0  # byte value used as end marker

def bwt_transform(data: bytes):
    """Return (last_column, primary_index). Naive O(n^2 log n)."""
    s = bytes([*data, SENTINEL])
    rotations = [s[i:] + s[:i] for i in range(len(s))]
    rotations.sort()
    last_col = bytearray()
    primary = -1
    for i, rot in enumerate(rotations):
        last_col.append(rot[-1])
        if rot == s:
            primary = i
    return bytes(last_col), primary

def bwt_inverse(last_col: bytes, primary: int) -> bytes:
    """
    Standard BWT inverse using LF mapping.
    """
    n = len(last_col)
    if n == 0:
        return b''
    
    # Count occurrences of each byte
    counts = [0] * 256
    for b in last_col:
        counts[b] += 1
    
    # Build cumulative starts array
    starts = [0] * 256
    total = 0
    for b in range(256):
        starts[b] = total
        total += counts[b]
    
    # Build ranks array - rank of each position
    ranks = []
    seen = [0] * 256
    for b in last_col:
        ranks.append(seen[b])
        seen[b] += 1
    
    # Reconstruct by following the LF mapping
    res = bytearray()
    idx = primary
    
    # Follow chain for n-1 iterations (one position is sentinel)
    for i in range(n - 1):
        b = last_col[idx]
        res.append(b)
        # LF mapping: find next index
        idx = starts[b] + ranks[idx]
    
    return bytes(res)
