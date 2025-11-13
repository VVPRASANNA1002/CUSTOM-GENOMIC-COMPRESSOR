# 1. First run this to reload the safe quality functions
from importlib import reload

def qual_delta_encode(q):
    """Safe delta encoding with clamping"""
    if not q: 
        return []
    out = [max(0, min(93, q[0]))]
    for i in range(1, len(q)):
        d = q[i] - q[i-1]
        out.append(max(0, min(255, d + 127)))
    return out

def qual_delta_decode(v):
    """Safe delta decoding with clamping"""
    if not v: 
        return []
    out = [max(0, min(93, v[0]))]
    for i in range(1, len(v)):
        d = v[i] - 127
        next_val = out[-1] + d
        out.append(max(0, min(93, next_val)))
    return out

print("✓ Safe quality score functions loaded")
