"""Game Token Templates - two example configurations for common gaming use‑cases.

These templates can be registered with the TokenFactoryEngine and used by the
Token Designer or Deploy Dashboard.  They illustrate:
  1) ERC‑1155 semi‑fungible game asset token (e.g., currency, equipment).
  2) ERC‑4626 vault representing a shared in‑game resource pool (e.g., gold reserve).
"""

from __future__ import annotations

from typing import Any, Dict


# ------------------------------------------------------------------ 
# Template 1: ERC‑1155 Game Asset Token
# ------------------------------------------------------------------
# This token represents a stackable in‑game item (e.g., gold coins, ammo).
# ERC‑1155 supports both fungible and non‑fungible in a single contract.
ERC1155_GAME_ASSET: Dict[str, Any] = {
    "template_id": "erc1155-game-asset",
    "standard": "ERC-1155",
    "description": "Semi‑fungible game asset (currency/equipment).",
    "bytecode_placeholder": "
        // Pseudo‑bytecode for an ERC‑1155 mint function
        // fn mint(address to, uint256 id, uint256 amount, bytes data) external",
    "required_params": [
        "name",          # string, e.g. "GoldCoin"
        "symbol",        # string, e.g. "GOLD"
        "decimals",      # uint8, e.g. 18
        "initial_supply",# uint256 amount to mint to deployer
    ],
    "example_params": {
        "name": "GoldCoin",
        "symbol": "GOLD",
        "decimals": 18,
        "initial_supply": "1000000",
    },
}

# ------------------------------------------------------------------
# Template 2: ERC‑4626 Game Resource Vault
# ------------------------------------------------------------------
# This vault ERC‑4626 holds a collective pool of a resource (e.g., a guild gold
# reserve) that players can deposit/withdraw from proportionally.
ERC4626_VAULT: Dict[str, Any] = {
    "template_id": "erc4626-vault",
    "standard": "ERC-4626",
    "description": "Vault representing a shared in‑game resource pool.",
    "bytecode_placeholder": "
        // Pseudo‑bytecode for an ERC‑4626 vault
        // Functions: deposit, withdraw, convertToShares, totalSupply",
    "required_params": [
        "name",              # string, e.g. "GuildGoldVault"
        "symbol",            # string, e.g. "GUILDGOLD"
        "decimals",          # uint8
        "initial_deposit",   # amount deposited by founder
        "manager",           # address allowed to manage the vault
    ],
    "example_params": {
        "name": "GuildGoldVault",
        "symbol": "GUILDGOLD",
        "decimals": 18,
        "initial_deposit": "500000",
        "manager": "0x0000000000000000000000000000000000000000",
    },
}


def list_game_templates() -> List[Dict[str, Any]]:
    """Return both game token templates as a list."""
    return [ERC1155_GAME_ASSET, ERC4626_VAULT]


if __name__ == "__main__":
    for t in list_game_templates():
        print(f"Template ID: {t['template_id']}")
        print(f"  Standard: {t['standard']}")
        print(f"  Description: {t['description']}")
        print(f"  Example params: {t['example_params']}\n")
