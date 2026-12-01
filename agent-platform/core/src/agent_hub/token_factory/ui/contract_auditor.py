"""Contract Auditor - basic static analysis stub.

Provides a simple GUI (Tkinter) that lets a user paste bytecode (or select a
pre‑registered template) and runs elementary checks: opcode frequency, presence
of dangerous CALLs, REVERT/SELFDESTRUCT patterns, and returns a short report.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
from typing import Any, Dict, List


class ContractAuditorApp(tk.Tk):
    """Main window for basic contract bytecode auditing."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Token Factory – Contract Auditor")
        self.geometry("800x500")
        self.configure(bg="#f5f5f5")

        # Top: input area
        input_frame = ttk.LabelFrame(self, text="Bytecode / Contract Source")
        input_frame.pack(fill=tk.X, padx=10, pady=5)
        self.source_text = scrolledtext.ScrolledText(input_frame, height=5)
        self.source_text.pack(fill=tk.X, padx=5, pady=5)

        # Buttons
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        ttk.Button(btn_frame, text="Analyze", command=self._analyze).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Load Template", command=self._load_template).pack(side=tk.LEFT, padx=5)

        # Results area
        result_frame = ttk.LabelFrame(self, text="Analysis Report")
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.result_text = scrolledtext.ScrolledText(result_frame, state="disabled")
        self.result_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Sample template placeholder
        self.templates: Dict[str, str] = {
            "erc20-basic": "PUSH1 60 PUSH1 40 PUSH1 00 CODEPUSH1 CODESEPARATOR POP POP PUSH1 00",
        }

    def _analyze(self) -> None:
        bytecode = self.source_text.get("1.0", "end-1c").strip()
        if not bytecode:
            # fallback to a default sample
            bytecode = self.templates.get("erc20-basic", "")
        report = self._simple_analysis(bytecode)
        self._display_report(report)

    def _simple_analysis(self, bytecode: str) -> Dict[str, Any]:
        pushes = bytecode.count("PUSH")
        calls = bytecode.count("CALL")
        returns = bytecode.count("RETURN")
        size = len(bytecode)
        has_selfdestruct = "SELFDESTRUCT" in bytecode.upper()
        has_revert = "REVERT" in bytecode.upper()
        return {
            "bytecode_size": size,
            "push_count": pushes,
            "call_count": calls,
            "return_count": returns,
            "has_selfdestruct": has_selfdestruct,
            "has_revert": has_revert,
            "risk_score": (calls * 2 + (1 if has_selfdestruct else 0)),
            "notes": "Basic static analysis placeholder.",
        }

    def _display_report(self, report: Dict[str, Any]) -> None:
        self.result_text.config(state="normal")
        self.result_text.delete(1.0, tk.END)
        for key, val in report.items():
            self.result_text.insert(tk.END, f"{key}: {val}\n")
        self.result_text.config(state="disabled")

    def _load_template(self) -> None:
        """Populate the source area with a selected template."""
        # Simple dialog to pick a template
        win = tk.Toplevel(self)
        win.title("Load Template")
        win.geometry("300x200")
        ttk.Label(win, text="Select template:").pack(pady=5)
        cmb = ttk.Combobox(win, values=list(self.templates.keys()))
        cmb.pack(pady=5)
        cmb.current(0)
        def apply():
            sel = cmb.get()
            if sel in self.templates:
                self.source_text.delete(1.0, tk.END)
                self.source_text.insert(tk.END, self.templates[sel])
                win.destroy()
        ttk.Button(win, text="Apply", command=apply).pack(pady=10)


if __name__ == "__main__":
    app = ContractAuditorApp()
    app.mainloop()
