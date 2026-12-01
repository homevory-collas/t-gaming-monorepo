"""Token Designer - drag-drop skeleton for building token configurations.

Provides a minimal UI framework (Tkinter-based) where users can drag standard
token templates (ERC-20, ERC-721, SPL, etc.) into a canvas, adjust parameters,
and generate the corresponding bytecode/template ID.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Any, Dict, List, Optional


class TokenDesignerApp(tk.Tk):
    """Main window for the Token Designer drag-drop interface."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Token Factory – Token Designer")
        self.geometry("900x600")
        self.configure(bg="#f0f0f0")

        # Left panel: template palette
        self.palette_frame = ttk.LabelFrame(self, text="Templates")
        self.palette_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        # Right canvas: design area
        self.canvas = tk.Canvas(self, bg="white", highlightthickness=0)
        self.canvas.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Sample templates
        self.templates: Dict[str, Dict[str, Any]] = {
            "erc20-basic": {"name": "ERC-20 Basic", "desc": "Minimal ERC-20 skeleton"},
            "erc721-collection": {"name": "ERC-721 Collection", "desc": "Standard NFT collection"},
            "spl-token": {"name": "SPL Token", "desc": "Solana SPL token"},
        }

        self._build_palette()

    def _build_palette(self) -> None:
        """Populate the left palette with drag‑drop items."""
        for tid, info in self.templates.items():
            btn = ttk.Button(self.palette_frame, text=info["name"],
                             command=lambda t=tid: self._drop_template(t))
            btn.pack(fill=tk.X, pady=2)

    def _drop_template(self, template_id: str) -> None:
        """Called when a template icon is dragged onto the canvas."""
        info = self.templates[template_id]
        # Create a simple placeholder rectangle on canvas
        x0, y0 = 100, 100
        rect = self.canvas.create_rectangle(x0, y0, x0+200, y0+50, fill="#add8e6", outline="#0066cc")
        text = self.canvas.create_text(x0+100, y0+25, text=f"{info['name']}\n({template_id})", fill="black")
        # Store reference so we can retrieve params later
        self.canvas._last_drop = {"id": template_id, "info": info, "rect": rect, "text": text}
        messagebox.showinfo("Template Dropped", f"Template '{info['name']}' placed on canvas.")

    def get_design(self) -> Dict[str, Any]:
        """Return the current design as a dict (for export or deployment)."""
        last = getattr(self.canvas, "_last_drop", None)
        if last is None:
            return {}
        return {"template_id": last["id"], "params": {},"description": last["info"]["desc"]}


if __name__ == "__main__":
    app = TokenDesignerApp()
    app.mainloop()
