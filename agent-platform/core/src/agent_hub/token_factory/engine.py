"""TokenFactory Core Engine - multi-chain deployer, template registry, bytecode analyzer.

This module implements the central engine that orchestrates token creation,
template management, and bytecode analysis across multiple blockchains.
"""

from __future__ import annotations

import abc
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Base classes
# ---------------------------------------------------------------------------


class BaseDeployer(abc.ABC):
    """Abstract base for a multi-chain token deployer."""

    @abc.abstractmethod
    def deploy(self, template_id: str, params: Dict[str, Any], sender: str) -> str:
        """Deploy a token using the given template and return the contract address."""


class BaseTemplateRegistry(abc.ABC):
    """Abstract base for a template registry storing token templates."""

    @abc.abstractmethod
    def register(self, template_id: str, bytecode: str, description: str) -> None:
        """Register a new template."""

    @abc.abstractmethod
    def get_template(self, template_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a template by id."""


class BaseBytecodeAnalyzer(abc.ABC):
    """Abstract base for analyzing contract bytecode."""

    @abc.abstractmethod
    def analyze(self, bytecode: str) -> Dict[str, Any]:
        """Return analysis results (e.g., opcodes used, safety flags)."""


# ---------------------------------------------------------------------------
# Implementations per chain
# ---------------------------------------------------------------------------


class EVMDeployer(BaseDeployer):
    """Deploy ERC-20/721/1155/4626 tokens on EVM-compatible chains."""

    def deploy(self, template_id: str, params: Dict[str, Any], sender: str) -> str:
        # Placeholder: in a real system this would call Hardhat/Foundry or an RPC.
        logger.info(f"EVM deploying template {template_id} with params {params} from {sender}")
        # Simulate address generation
        return "0x" + "{:040x}".format(hash((template_id, sender)) & ((1 << 160) - 1))


class SolanaDeployer(BaseDeployer):
    """Deploy SPL tokens and Metaplex NFTs on Solana."""

    def deploy(self, template_id: str, params: Dict[str, Any], sender: str) -> str:
        logger.info(f"Solana deploying template {template_id} with params {params} from {sender}")
        return "SolanaPublicKeyPlaceholder"


class BTCDeployer(BaseDeployer):
    """Deploy Ordinals / Taproot token inscriptions on Bitcoin."""

    def deploy(self, template_id: str, params: Dict[str, Any], sender: str) -> str:
        logger.info(f"BTC deploying template {template_id} with params {params} from {sender}")
        # Placeholder script hash
        return "btc1" + "{:s}".format(hash((template_id, sender)) % (2**160))


# ---------------------------------------------------------------------------
# Template Registry (in-memory for demo; persist to DB in production)
# ---------------------------------------------------------------------------


class InMemoryTemplateRegistry(BaseTemplateRegistry):
    """Simple registry storing templates dict."""

    def __init__(self) -> None:
        self._templates: Dict[str, Dict[str, Any]] = {}

    def register(self, template_id: str, bytecode: str, description: str) -> None:
        self._templates[template_id] = {"bytecode": bytecode, "description": description}
        logger.info(f"Template '{template_id}' registered.")

    def get_template(self, template_id: str) -> Optional[Dict[str, Any]]:
        return self._templates.get(template_id)


# ---------------------------------------------------------------------------
# Bytecode Analyzers
# ---------------------------------------------------------------------------


class EVMBytecodeAnalyzer(BaseBytecodeAnalyzer):
    """Analyze EVM bytecode for ERC patterns, safety checks."""

    def analyze(self, bytecode: str) -> Dict[str, Any]:
        pushes = bytecode.count("PUSH")
        calls = bytecode.count("CALL")
        returns = bytecode.count("RETURN")
        size = len(bytecode)
        return {
            "bytecode_size": size,
            "push_count": pushes,
            "call_count": calls,
            "return_count": returns,
            "has_constructor": "CONSTRUCTOR" in bytecode.upper(),
            "notes": "Basic EVM static analysis placeholder.",
        }


class SolanaBytecodeAnalyzer(BaseBytecodeAnalyzer):
    """Analyze Solana program idl / compiled script bytecode."""

    def analyze(self, bytecode: str) -> Dict[str, Any]:
        size = len(bytecode)
        return {
            "program_size": size,
            "instruction_count": bytecode.count("Instruction"),
            "notes": "Basic Solana program analysis placeholder.",
        }


class BTCBytecodeAnalyzer(BaseBytecodeAnalyzer):
    """Analyze Bitcoin Script / Taproot leaf scripts."""

    def analyze(self, script: str) -> Dict[str, Any]:
        ops = [token for token in script.split() if token.startswith("OP_")]
        return {
            "script_length": len(script),
            "op_count": len(ops),
            "op_types": list(set(ops)),
            "notes": "Basic Bitcoin script analysis placeholder.",
        }


# ---------------------------------------------------------------------------
# TokenFactoryEngine orchestration
# ---------------------------------------------------------------------------


class TokenFactoryEngine:
    """Core engine that ties together deployers, registries, and analyzers.

    Responsibilities:
    - Manage per-chain deployers (EVM, Solana, BTC).
    - Hold a registry of token templates.
    - Provide a unified API to analyze bytecode and deploy tokens.
    """

    CHAINS = {"evm", "solana", "btc"}

    def __init__(self) -> None:
        self.registries: Dict[str, BaseTemplateRegistry] = {
            "evm": InMemoryTemplateRegistry(),
            "solana": InMemoryTemplateRegistry(),
            "btc": InMemoryTemplateRegistry(),
        }
        self.deployers: Dict[str, BaseDeployer] = {
            "evm": EVMDeployer(),
            "solana": SolanaDeployer(),
            "btc": BTCDeployer(),
        }
        self.analyzers: Dict[str, BaseBytecodeAnalyzer] = {
            "evm": EVMBytecodeAnalyzer(),
            "solana": SolanaBytecodeAnalyzer(),
            "btc": BTCBytecodeAnalyzer(),
        }

    # ------------------------------------------------------------------
    # Template management
    # ------------------------------------------------------------------

    def register_template(self, chain: str, template_id: str, bytecode: str, description: str) -> None:
        if chain not in self.CHAINS:
            raise ValueError(f"Unsupported chain '{chain}'. Choose from {self.CHAINS}")
        self.registries[chain].register(template_id, bytecode, description)

    def get_template(self, chain: str, template_id: str) -> Optional[Dict[str, Any]]:
        return self.registries[chain].get_template(template_id)

    # ------------------------------------------------------------------
    # Bytecode analysis
    # ------------------------------------------------------------------

    def analyze_bytecode(self, chain: str, artifact: str) -> Dict[str, Any]:
        if chain not in self.CHAINS:
            raise ValueError(f"Unsupported chain '{chain}'")
        return self.analyzers[chain].analyze(artifact)

    # ------------------------------------------------------------------
    # Deployment
    # ------------------------------------------------------------------

    def deploy_token(self, chain: str, template_id: str, params: Dict[str, Any], sender: str) -> str:
        if chain not in self.CHAINS:
            raise ValueError(f"Unsupported chain '{chain}'")
        template = self.get_template(chain, template_id)
        if template is None:
            raise KeyError(f"Template '{template_id}' not found on chain '{chain}'")
        deployer = self.deployers[chain]
        return deployer.deploy(template_id, params, sender)

    # ------------------------------------------------------------------
    # List templates
    # ------------------------------------------------------------------

    def list_templates(self, chain: str) -> List[Dict[str, Any]]:
        return list(self.registries[chain]._templates.values())


# ---------------------------------------------------------------------------
# Example usage (can be removed or kept for testing)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Basic smoke test
    engine = TokenFactoryEngine()

    # Register a dummy ERC-20 template
    evm_bytecode = "PUSH1 60 PUSH1 40 PUSH1 00 CODEPUSH1 CODESEPARATOR POP POP PUSH1 00 EXPONENTIAL"
    engine.register_template("evm", "erc20-basic", evm_bytecode, "Minimal ERC-20 skeleton")

    info = engine.get_template("evm", "erc20-basic")
    print("Template retrieved:", info)

    analysis = engine.analyze_bytecode("evm", evm_bytecode)
    print("Analysis:", analysis)

    addr = engine.deploy_token("evm", "erc20-basic", {"name": "GAME", "symbol": "GME"}, "0xDeployer")
    print("Deployed address:", addr)
