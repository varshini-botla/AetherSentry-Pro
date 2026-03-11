from __future__ import annotations
from typing import List, Tuple, Dict

# CRC utility functions: polynomial parsing, modulo-2 division, encode/decode, error injection

PRESET_POLYS: Dict[str, Dict] = {
    "CRC-8 (SMBus)": {"poly": "0x07", "init": 0x00, "xor_out": 0x00, "ref_in": False, "ref_out": False},
    "CRC-10 (ATM)": {"poly": "0x233", "init": 0x00, "xor_out": 0x00, "ref_in": False, "ref_out": False},
    "CRC-16 (Modbus)": {"poly": "0x8005", "init": 0xFFFF, "xor_out": 0x0000, "ref_in": True, "ref_out": True},
    "CRC-16 (CCITT-FALSE)": {"poly": "0x1021", "init": 0xFFFF, "xor_out": 0x0000, "ref_in": False, "ref_out": False},
    "CRC-32 (Ethernet)": {"poly": "0x04C11DB7", "init": 0xFFFFFFFF, "xor_out": 0xFFFFFFFF, "ref_in": True, "ref_out": True},
    "CRC-32C (Castagnoli)": {"poly": "0x1EDC6F41", "init": 0xFFFFFFFF, "xor_out": 0xFFFFFFFF, "ref_in": True, "ref_out": True},
}


def poly_to_bits(poly_str: str) -> List[int]:
    """Parse polynomial string (e.g., "0x1021", "110101") to bit list MSB->LSB including implicit top 1.
    The highest degree equals len(bits)-1.
    """
    s = poly_str.strip().lower()
    if s.startswith("0x"):
        n = int(s, 16)
        bits = list(map(int, bin(n)[2:]))
    elif all(c in "01" for c in s):
        bits = list(map(int, s))
    else:
        raise ValueError("Polynomial must be hex (0x...) or binary string")
    # Ensure leading 1 (generator must be primitive with MSB 1)
    if bits[0] != 1:
        raise ValueError("Generator polynomial must have leading 1 bit")
    return bits


def message_to_bits(msg: str, interpret: str = "ascii") -> List[int]:
    """Convert message to bits.
    interpret: 'ascii' or 'bin' (when input is a bit string)
    """
    if interpret == "bin":
        if not set(msg) <= {"0", "1"}:
            raise ValueError("Binary input must contain only 0/1")
        return [int(b) for b in msg]
    b = msg.encode("utf-8")
    bits: List[int] = []
    for byte in b:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits


def bits_to_hex(bits: List[int]) -> str:
    if not bits:
        return "0x0"
    s = ''.join(map(str, bits))
    val = int(s, 2)
    w = (len(bits) + 3) // 4
    return f"0x{val:0{w}X}"


def reflect(bits: List[int]) -> List[int]:
    """Reverse bit order within a list."""
    return bits[::-1]

def xor_bits(bits: List[int], val: int, length: int) -> List[int]:
    """XOR bits with a numeric value of a specific length."""
    val_bits = [int(x) for x in bin(val)[2:].zfill(length)]
    # Match lengths from the end (LSB)
    return [b ^ v for b, v in zip(bits, val_bits)]

def modulo2_division(dividend: List[int], divisor: List[int]) -> Tuple[List[int], List[int]]:
    """Binary polynomial long division (XOR for subtraction).
    dividend and divisor are MSB-first bit arrays; divisor[0] must be 1.
    Returns (quotient, remainder). Remainder degree < len(divisor)-1.
    """
    if not divisor or divisor[0] != 1:
        raise ValueError("Divisor must start with 1")
    n = len(dividend)
    m = len(divisor)
    # Copy to avoid mutation of input
    rem = dividend[:]
    quot = [0] * (n - m + 1) if n >= m else []
    for i in range(len(quot)):
        if rem[i] == 1:
            quot[i] = 1
            for j in range(m):
                rem[i + j] ^= divisor[j]
    remainder = rem[-(m - 1):] if m > 1 else []
    return quot, remainder


def crc_encode(msg_bits: List[int], gen: List[int], 
               init: int = 0, xor_out: int = 0, 
               ref_in: bool = False, ref_out: bool = False) -> Tuple[List[int], List[int]]:
    """Compute CRC with optional reflection, init, and xor_out."""
    r = len(gen) - 1
    
    # Apply input reflection (usually byte-by-byte, but here we simplify to full message reflection if requested)
    # Most standards reflect each byte's bits.
    proc_bits = msg_bits[:]
    if ref_in:
        # Reflect in blocks of 8 if possible, otherwise whole thing
        new_bits = []
        for i in range(0, len(proc_bits), 8):
            chunk = proc_bits[i:i+8]
            if len(chunk) < 8: chunk = chunk + [0]*(8-len(chunk))
            new_bits.extend(chunk[::-1])
        proc_bits = new_bits
    
    # Initialize with init value
    padded = proc_bits + [0] * r
    if init != 0:
        init_bits = [int(x) for x in bin(init)[2:].zfill(r)]
        for i in range(min(r, len(padded))):
            padded[i] ^= init_bits[i]
            
    _, remainder = modulo2_division(padded, gen)
    
    # Apply output reflection and Final XOR
    if ref_out:
        remainder = remainder[::-1]
    
    if xor_out != 0:
        remainder = xor_bits(remainder, xor_out, r)
        
    codeword = msg_bits + remainder
    return codeword, remainder


def crc_syndrome(codeword: List[int], gen: List[int]) -> List[int]:
    _, rem = modulo2_division(codeword, gen)
    return rem


def crc_decode(codeword: List[int], gen: List[int]) -> Tuple[bool, List[int]]:
    """Return (is_valid, message_bits). Drops r CRC bits from end regardless of validity."""
    r = len(gen) - 1
    is_valid = all(b == 0 for b in crc_syndrome(codeword, gen))
    msg_bits = codeword[:-r] if r > 0 else codeword[:]
    return is_valid, msg_bits


def inject_errors(bits: List[int], positions: List[int]) -> List[int]:
    out = bits[:]
    for p in positions:
        if 0 <= p < len(out):
            out[p] ^= 1
    return out


def random_channel(bits: List[int], ber: float, rng=None) -> List[int]:
    import random
    rnd = rng or random
    out = []
    for b in bits:
        if rnd.random() < ber:
            out.append(b ^ 1)
        else:
            out.append(b)
    return out


def division_trace(dividend: List[int], divisor: List[int]) -> List[Dict]:
    """Return a step-by-step trace of the long division for visualization.
    Each step dict contains: index, before_slice, xor_with, after_slice.
    """
    if not divisor or divisor[0] != 1:
        raise ValueError("Divisor must start with 1")
    n = len(dividend)
    m = len(divisor)
    rem = dividend[:]
    steps: List[Dict] = []
    L = n - m + 1
    for i in range(max(L, 0)):
        if rem[i] == 1:
            before = rem[i:i+m]
            after = before[:]
            for j in range(m):
                rem[i + j] ^= divisor[j]
                after[j] ^= divisor[j]
            steps.append({
                "index": i,
                "before": before,
                "xor_with": divisor[:],
                "after": rem[i:i+m],
            })
        else:
            steps.append({
                "index": i,
                "before": rem[i:i+m],
                "xor_with": [0]*m,
                "after": rem[i:i+m],
            })
    return steps


def bits_to_str(bits: List[int]) -> str:
    return ''.join(str(b) for b in bits)


def str_to_bits(s: str) -> List[int]:
    return [int(c) for c in s if c in '01']
