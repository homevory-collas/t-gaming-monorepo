"""EVM Analyzer - ERC-20/721/1155/4626.

Provides bytecode analysis, template detection, and ABI inference for common
EVM token standards.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional


def analyze_bytecode(bytecode: str) -> Dict[str, Any]:
    """Perform basic static analysis on EVM bytecode."""
    pushes = bytecode.count("PUSH")
    pops = bytecode.count("POP")
    calls = bytecode.count("CALL")
    returns = bytecode.count("RETURN")
    size = len(bytecode)
    # Heuristic detection of ERC patterns
    is_erc20 = _has_erc20_signature(bytecode)
    is_erc721 = _has_erc721_signature(bytecode)
    is_erc1155 = _has_erc1155_signature(bytecode)
    is_vault = _has_vault_signature(bytecode)
    return {
        "bytecode_size": size,
        "push_count": pushes,
        "pop_count": pops,
        "call_count": calls,
        "return_count": returns,
        "is_erc20": is_erc20,
        "is_erc721": is_erc721,
        "is_erc1155": is_erc1155,
        "is_vault": is_vault,
        "notes": "Basic EVM static analysis placeholder.",
    }


def _has_erc20_signature(bytecode: str) -> bool:
    # Look for transfer(address,uint256) selector: bytes4(keccak256("transfer(address,uint256)")) = 0xa9059cbb
    return "a9059cbb" in bytecode.lower()


def _has_erc721_signature(bytecode: str) -> bool:
    return "0x8c5be1e5" in bytecode.lower()  # safeTransferFrom


def _has_erc1155_signature(bytecode: str) -> bool:
    return "0x4e687b71" in bytecode.lower()  # safeTransferFrom


def _has_vault_signature(bytecode: str) -> bool:
    # ERC-4626 vault typically has totalSupply and convertToShares
    return "totalsupply" in bytecode.lower() or "convertToshares" in bytecode.lower()


def infer_abi(bytecode: str) -> Optional[Dict[str, Any]]:
    """Try to extract a minimal ABI from bytecode (very limited)."""
    # In practice, use tools like ethabi or Slither.
    # Here we just return placeholders based on detected standards.
    standards = []
    if _has_erc20_signature(bytecode):
        standards.append("erc20")
    if _has_erc721_signature(bytecode):
        standards.append("erc721")
    if _has_erc1155_signature(bytecode):
        standards.append("erc1155")
    if _has_vault_signature(bytecode):
        standards.append("erc4626")
    if not standards:
        return None
    return {"standard": standards, "placeholder": True}


# Example usage
if __name__ == "__main__":
    sample_erc20 = "PUSH1 60 PUSH1 40 PUSH1 00 CODEPUSH1 CODESEPARATOR POP POP PUSH1 00 EXPONENTIAL"
    # Append selector for demo
    sample_erc20_with_sel = sample_erc20 + "a9059cbb"
    print("Analysis:", analyze_bytecode(sample_erc20_with_sel))
    print("ABI inference:", infer_abi(sample_erc20_with_sel))
