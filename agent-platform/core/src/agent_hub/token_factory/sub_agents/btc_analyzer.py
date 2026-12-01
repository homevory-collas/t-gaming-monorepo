"""BTC Analyzer - Bitcoin Script, Taproot, Ordinals.

Provides analysis utilities for Bitcoin script patterns, Taproot leaf detection,
and Ordinals metadata handling.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional


def parse_script(script_hex: str) -> List[str]:
    """Convert a hex script to a list of opcodes (simplified)."""
    # Strip 0x prefix if present
    hex_str = script_hex.replace("0x", "").strip()
    # Each opcode is 1 or 2 hex digits; simplified parsing
    ops: List[str] = []
    while hex_str:
        # Try 2‑digit opcode first
        if len(hex_str) >= 2:
            byte = int(hex_str[:2], 16)
            hex_str = hex_str[2:]
        else:
            byte = int(hex_str, 16)
            hex_str = ""
        # Map common opcodes
        op_name = _opcode_to_name(byte)
        ops.append(op_name)
    return ops


def _opcode_to_name(byte: int) -> str:
    # Minimal mapping for common Bitcoin script opcodes
    mapping = {
        0: "OP_0",
        76: "OP_DUP",
        84: "OP_HASH160",
        85: "OP_EQUAL",
        86: "OP_EQUALVERIFY",
        87: "OP_CHECKSIG",
        173: "OP_CHECKSIGVERIFY",
        164: "OP_IF",
        165: "OP_NOTIF",
        166: "OP_ELSE",
        167: "OP_ENDIF",
        168: "OP_VERIFY",
        169: "OP_CHECKMULTISIG",
        174: "OP_1ADD",
        175: "OP_1SUB",
        176: "OP_NEGATE",
        177: "OP_ABS",
        178: "OP_BOOLAND",
        179: "OP_BOOLOR",
        180: "OP_NUMEQUAL",
        181: "OP_NUMEQUALVERIFY",
        182: "OP_LESSTHAN",
        183: "OP_GREATERTHAN",
        184: "OP_MIN",
        185: "OP_MAX",
    }
    return mapping.get(byte, f"OP_{byte}")


def detect_taproot_leaf(script_hex: str) -> Optional[Dict[str, Any]]:
    """Detect if a script is a Taproot leaf (odd stack item)."""
    ops = parse_script(script_hex)
    # Taproot leaf detection is simplistic: check for an OP_IF/OP_ELSE/OP_ENDIF
    # pattern with a single data push before IF.
    if "OP_IF" in ops and "OP_ENDIF" in ops:
        # Return placeholder info
        return {"is_taproot_leaf": True, "leaf_type": "unknown", "script_hex": script_hex}
    return {"is_taproot_leaf": False, "script_hex": script_hex}


def extract_ordinals_metadata(script_hex: str) -> Optional[Dict[str, Any]]:
    """Attempt to extract Ordinals metadata (e.g., content commitment) from a script."""
    # Ordinals typically use OP_RETURN with a push of content hash.
    if "OP_RETURN" not in script_hex:
        return None
    # Very naive search for a 32‑byte hash after OP_RETURN
    pattern = r"OP_RETURN ([0-9a-f]{64})"
    m = re.search(pattern, script_hex, re.IGNORECASE)
    if m:
        return {"content_hash": m.group(1), "raw_script": script_hex}
    return None


# Example usage (can be removed)
if __name__ == "__main__":
    sample = "a914" + "0" * 20  # OP_HASH160 push
    print("Parsed ops:", parse_script(sample))
    print("Taproot detect:", detect_taproot_leaf(sample))
    print("Ordinals metadata:", extract_ordinals_metadata("6a24aa21ed" + "0" * 32))
