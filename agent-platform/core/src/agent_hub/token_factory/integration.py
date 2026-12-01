"""Integration stubs for WalletConnect/RainbowKit and indexers (The Graph, SubQuery).

This module provides lightweight placeholder classes that can be expanded
with real RPC clients, authentication flows, and GraphQL/SubQuery queries.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


# ------------------------------------------------------------------
# WalletConnector – stub for WalletConnect and RainbowKit
# ------------------------------------------------------------------

class WalletInfo:
    """Minimal wallet metadata."""
    def __init__(self, address: str, name: str, version: str, chain_id: int) -> None:
        self.address = address
        self.name = name
        self.version = version
        self.chain_id = chain_id

    def __repr__(self) -> str:
        return f"WalletInfo({self.address[:6]}…{self.address[-4:]}, {self.name})"


class WalletConnector:
    """Abstract connector for external wallets (WalletConnect, RainbowKit).

    Provides a minimal API to:
    - request accounts
    - switch chains
    - sign messages/transactions (stub)
    - retrieve wallet info
    """

    def __init__(self, provider_url: Optional[str] = None) -> None:
        self._provider_url = provider_url
        self._account: Optional[str] = None
        self._chain_id: Optional[int] = None
        self._wallet_info: Optional[WalletInfo] = None
        # In a real implementation we would initialise WalletConnect or
        # RainbowKit SDK here.

    @property
    def account(self) -> Optional[str]:
        return self._account

    @property
    def chain_id(self) -> Optional[int]:
        return self._chain_id

    def request_accounts(self) -> List[str]:
        """Prompt the user to select an account (stub)."""
        # Placeholder: return a mock account
        self._account = "0x mock account"
        self._chain_id = 1  # Ethereum mainnet by default
        return [self._account]

    def switch_chain(self, chain_id: int) -> None:
        """Switch the connected wallet to the given chain ID (stub)."""
        logger.info(f"Switching chain to {chain_id}")
        self._chain_id = chain_id

    def sign_typed_data(self, data: Dict[str, Any]) -> str:
        """Sign typed data (stub – returns a placeholder signature)."""
        # In production this would call wallet_signTypedData etc.
        return "0x" + "a" * 64

    def sign_transaction(self, tx: Dict[str, Any]) -> str:
        """Sign a raw transaction (stub)."""
        return "0x" + "b" * 64

    def get_wallet_info(self) -> Optional[WalletInfo]:
        """Return wallet metadata if available."""
        return self._wallet_info

    def set_wallet_info(self, info: WalletInfo) -> None:
        """Set wallet metadata (called by UI after connection)."""
        self._wallet_info = info


# ------------------------------------------------------------------
# Indexer stubs – The Graph and SubQuery
# ------------------------------------------------------------------

class GraphQuery:
    """Very small wrapper around a The Graph subgraph query.

    Typical usage:
        q = GraphQuery("https://api.thegraph.com/subgraphs/name/...")
        result = q.query("{ token(id:\"0x...\") { name symbol } }")
    """

    def __init__(self, subgraph_url: str) -> None:
        self.subgraph_url = subgraph_url

    def query(self, gql: str, variables: Optional[Dict[str, Any]] = None) -> Any:
        """Execute a GraphQL query (stub – returns placeholder data)."""
        logger.info(f"Graph query sent to {self.subgraph_url}")
        # Normally we would use requests.post with the Graph HTTP endpoint.
        # For now return a dummy structure.
        return {"data": {"token": {"name": "Placeholder", "symbol": "PLH"}}}


class SubQueryClient:
    """Stub for SubQuery (Polkadot/Substrate) indexer.

    Provides a simple interface to fetch on‑chain events or state changes.
    """

    def __init__(self, endpoint: str) -> None:
        self.endpoint = endpoint

    def fetch_events(self, network: str, module: str, function: str, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Fetch events from SubQuery (stub)."""
        logger.info(f"SubQuery fetch: {network}/{module}.{function} with {params}")
        # Placeholder response
        return [
            {
                "event": "Deposit",
                "player": "0xPlayer1",
                "amount": "100",
                "block": 1234567,
            }
        ]


# ------------------------------------------------------------------
# Example usage (can be removed or kept for testing)
# ------------------------------------------------------------------

if __name__ == "__main__":
    # Wallet connector demo
    conn = WalletConnector()
    accounts = conn.request_accounts()
    print("Connected account:", accounts)
    info = conn.get_wallet_info()
    if info is None:
        info = WalletInfo(address="0x1234...", name="MetaMask", version="10.22.3", chain_id=1)
        conn.set_wallet_info(info)
    print("Wallet info:", info)

    # Graph query demo
    gq = GraphQuery("https://api.thegraph.com/subgraphs/name/ethereum/example")
    result = gq.query("{ token(id:\"0xc02aaa\" ) { name symbol } }")
    print("Graph result:", result)

    # SubQuery demo
    sq = SubQueryClient("https://api.substrate.io")
    events = sq.fetch_events(
        network="polkadot",
        module="system",
        function="extrinsicSuccess",
        params={"hash": "0xabcdef"},
    )
    print("SubQuery events:", events)
