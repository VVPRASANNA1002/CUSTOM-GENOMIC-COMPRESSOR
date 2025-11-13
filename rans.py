import struct

# Use smaller state to avoid overflow
RANS_PREC_BITS = 10  # Reduced from 12
RANS_SCALE = 1 << RANS_PREC_BITS  # 1024
RANS_L = 1 << 15  # Reduced from 1 << 23 (32768 instead of 8388608)

class RansModel:
    def __init__(self, freqs):
        """Initialize rANS model with frequency normalization."""
        total = sum(freqs)
        if total == 0:
            # Handle edge case: all frequencies are 0
            scaled = [1] * len(freqs)
        else:
            # Scale frequencies to sum to RANS_SCALE
            scaled = [max(1, (f * RANS_SCALE) // total) if f > 0 else 0 for f in freqs]
        
        # Adjust to ensure sum equals RANS_SCALE exactly
        diff = RANS_SCALE - sum(scaled)
        i = 0
        while diff != 0:
            j = i % len(scaled)
            if diff > 0 and freqs[j] > 0:
                scaled[j] += 1
                diff -= 1
            elif diff < 0 and scaled[j] > 1:
                scaled[j] -= 1
                diff += 1
            i += 1
            if i > len(scaled) * 1000:
                break
        
        self.freqs = scaled
        self.total_freq = sum(scaled)
        
        # Build cumulative frequency table
        self.cum = [0]
        cumulative = 0
        for f in scaled:
            cumulative += f
            self.cum.append(cumulative)
        
        self.symbols = list(range(len(freqs)))

    def lookup(self, sym):
        """Return (cumulative_freq, freq) for symbol."""
        return self.cum[sym], self.freqs[sym]
    
    def find_symbol(self, cumulative):
        """Find symbol from cumulative frequency (for decoding)."""
        for s in range(len(self.freqs)):
            if self.cum[s] <= cumulative < self.cum[s + 1]:
                return s
        return len(self.freqs) - 1


def rans_encode(symbols, model):
    """
    Encode symbols using rANS with smaller state size to avoid overflow.
    """
    state = RANS_L
    out = bytearray()
    
    # Encode symbols in REVERSE order
    for s in reversed(symbols):
        start, freq = model.lookup(s)
        
        if freq == 0:
            raise ValueError(f"Symbol {s} has zero frequency!")
        
        # Renormalization: ensure state stays in valid range
        while state >= ((RANS_L >> RANS_PREC_BITS) * freq):
            out.append(state & 0xFF)
            state >>= 8
        
        # Update state
        state = ((state // freq) * model.total_freq) + (state % freq) + start
    
    # Write final state as 3 bytes (sufficient for our smaller state)
    out.append(state & 0xFF)
    out.append((state >> 8) & 0xFF)
    out.append((state >> 16) & 0xFF)
    
    # Return bytes in REVERSE order
    return bytes(out[::-1])


def rans_decode(data, model, length):
    """
    Decode rANS encoded data.
    """
    if len(data) < 3:
        return []
    
    # Read initial state from first 3 bytes
    state = data[0] | (data[1] << 8) | (data[2] << 16)
    pos = 3
    output = []
    
    # Decode in FORWARD order
    for i in range(length):
        # Find symbol from current state
        cumulative = state % model.total_freq
        s = model.find_symbol(cumulative)
        
        start, freq = model.lookup(s)
        
        if freq == 0:
            break
        
        output.append(s)
        
        # Update state
        state = freq * (state // model.total_freq) + (state % model.total_freq) - start
        
        # Renormalization: read bytes when state is too small
        while state < RANS_L:
            if pos >= len(data):
                break
            state = (state << 8) | data[pos]
            pos += 1
    
    return output
