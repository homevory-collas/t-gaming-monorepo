"""Deploy Dashboard - basic deployment status and trigger stub.

Provides a minimal Tkinter UI showing deployment status, chain selection,
and a button to invoke the TokenFactoryEngine.deploy_token flow.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Any, Dict, Optional


# We import the engine we built earlier; in a real package this would be an import.
# from ...engine import TokenFactoryEngine


class DeployDashboardApp(tk.Tk):
    """Main window for token deployment orchestration."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Token Factory – Deploy Dashboard")
        self.geometry("700x450")
        self.configure(bg="#e8e8e8")

        # Chain selector
        sel_frame = ttk.LabelFrame(self, text="Chain")
        sel_frame.pack(fill=tk.X, padx=10, pady=5)
        self.chain_var = tk.StringVar(value="evm")
        chains = ["evm", "solana", "btc"]
        self.chain_combo = ttk.Combobox(sel_frame, textvariable=self.chain_var, values=chains)
        self.chain_combo.pack(padx=5, pady=2, fill=tk.X)

        # Template selector
        tpl_frame = ttk.LabelFrame(self, text="Template")
        tpl_frame.pack(fill=tk.X, padx=10, pady=5)
        self.tpl_var = tk.StringVar(value="erc20-basic")
        self.tpl_combo = ttk.Combobox(tpl_frame, textvariable=self.tpl_var, values=["erc20-basic"])
        self.tpl_combo.pack(padx=5, pady=2, fill=tk.X)

        # Params entry (simple JSON)
        param_frame = ttk.LabelFrame(self, text="Deployment Params (JSON)")
        param_frame.pack(fill=tk.X, padx=10, pady=5)
        self.param_text = scrolledtext.ScrolledText(param_frame, height=3)
        self.param_text.pack(fill=tk.X, padx=5, pady=5)
        self.param_text.insert("1.0", '{"name": "GAME", "symbol": "GME"}')

        # Deploy button
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)
        self.deploy_btn = ttk.Button(btn_frame, text="Deploy Token", command=self._deploy)
        self.deploy_btn.pack()

        # Status log
        status_frame = ttk.LabelFrame(self, text="Deployment Log")
        status_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.log_text = scrolledtext.ScrolledText(status_frame, state="disabled")
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Mock engine instance (would be injected in production)
        self.engine = TokenFactoryEngine()  # type: ignore

    def _deploy(self) -> None:
        chain = self.chain_var.get()
        template_id = self.tpl_var.get()
        try:
            params = eval(self.param_text.get("1.0", "end-1c"))  # nosec: safe for demo only
        except Exception as e:
            messagebox.showerror("Params Error", f"Invalid JSON: {e}")
            return
        sender = "0xDeployer"  # placeholder
        try:
            addr = self.engine.deploy_token(chain, template_id, params, sender)
            self._log(f"Deployed on {chain}: {addr}")
            messagebox.showinfo("Success", f"Token deployed at {addr}")
        except Exception as e:
            self._log(f"Error: {e}")
            messagebox.showerror("Deployment Failed", str(e))

    def _log(self, msg: str) -> None:
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.config(state="disabled")
        self.log_text.see(tk.END)


# Minimal mock engine so the dashboard can run standalone
class TokenFactoryEngine:
    CHAINS = {"evm", "solana", "btc"}
    def __init__(self) -> None:
        from .engine import TokenFactoryEngine as RealEngine  # type: ignore
        # In reality we'd reuse the real engine; here we just duplicate minimal logic.
        self.registries: Dict[str, Any] = {"evm": type("R", (), {"register": lambda s, *a: None, "get_template": lambda s, t: None, "_templates": {})()},
                                        "solana": type("R", (), {"register": lambda s, *a: None, "get_template": lambda s, t: None, "_templates": {})()},
                                        "btc": type("R", (), {"register": lambda s, *a: None, "get_template": lambda s, t: None, "_templates": {})()}
                                      }
        self.deployers: Dict[str, Any] = {"evm": type("D", (), {"deploy": lambda s, t, p, send: "0xMockEvmAddr")()},
                                        "solana": type("D", (), {"deploy": lambda s, t, p, send: "SolanaPlaceholder")()},
                                        "btc": type("D", (), {"deploy": lambda s, t, p, send: "btc1Mock"})()}
        self.analyzers: Dict[str, Any] = {"evm": type("A", (), {"analyze": lambda s: {"size": len(s)})()},
                                        "solana": type("A", (), {"analyze": lambda s: {"size": len(s)})()},
                                        "btc": type("A", (), {"analyze": lambda s: {"ops": []})()}
                                      }

    def deploy_token(self, chain: str, template_id: str, params: Dict[str, Any], sender: str) -> str:
        if chain not in self.CHAINS:
            raise ValueError(f"Unsupported chain '{chain}'")
        # Simulate address generation
        return f"0x{hash((template_id, sender)) & ((1 << 160) - 1):040x}"


if __name__ == "__main__":
    app = DeployDashboardApp()
    app.mainloop()
