from __future__ import annotations
from typing import List


def graphviz_crc_block(gen_name: str, degree: int) -> str:
    """Return Graphviz DOT for a simple CRC encoder block diagram."""
    return f"""
    digraph G {{
      rankdir=LR;
      node [shape=box, style=rounded];
      src [label="Message Bits"];
      app [label="Append r={degree} Zeros"];
      div [label="Modulo-2 Division\nby {gen_name}"];
      rem [label="Remainder (CRC)"];
      join [label="Append CRC"];
      code [label="Codeword"];
      src -> app -> div -> rem;
      src -> join;
      rem -> join;
      join -> code;
    }}
    """.strip()


def graphviz_crc_flow() -> str:
    return """
    digraph F {
      rankdir=TB;
      node [shape=box, style=rounded];
      start [shape=circle, label="Start"];
      inp [label="Input Message, Generator"];
      enc [label="Compute CRC (Modulo-2 Division)"];
      tx [label="Transmit Codeword"];
      ch [label="Channel (Errors)"];
      rx [label="Receiver"];
      syn [label="Syndrome = Divide codeword by G(x)"];
      chk [shape=diamond, label="Syndrome == 0?"];
      ok [label="Accept, Strip CRC"];
      nok [label="Error Detected"];
      end [shape=circle, label="End"];
      start -> inp -> enc -> tx -> ch -> rx -> syn -> chk;
      chk -> ok [label="Yes"];
      chk -> nok [label="No"];
      ok -> end;
      nok -> end;
    }
    """.strip()


def format_bits(bits: List[int], group: int = 4) -> str:
    s = ''.join(str(b) for b in bits)
    if group <= 0:
        return s
    parts = [s[i:i+group] for i in range(0, len(s), group)]
    return ' '.join(parts)
