"""
Features:
  - Mouse-wheel zoom
  - Click-and-drag panning
  - Dynamic axis scaling
  - Reset View button
  - Coordinate tracking (status bar)
  - Multiple root markers
  - Smooth navigation
"""

import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import tkinter as tk


# ── Design tokens (must match T dict in themes.py) ─────────────────────────
_BG_DARK  = "#0A1628"
_BG_PANEL = "#1E293B"
_BG_GRID  = "#111827"
_ACCENT   = "#4ADE80"
_CYAN     = "#38BDF8"
_RED      = "#F87171"
_ORANGE   = "#FB923C"
_MUTED    = "#64748B"
_TEXT     = "#F8FAFC"

_ROOT_COLORS = [_ACCENT, _CYAN, _ORANGE, "#A78BFA", "#F472B6", "#FBBF24"]


# ── Standalone plot helper (used when no interactivity needed) ──────────────
def plot_root_function(ax, func, root=None, roots=None, xl=None, xu=None):
    """
    Draw f(x) on *ax* with root markers. Stateless — does not own the canvas.
    """
    # Build x range
    x_min, x_max = _choose_range(root, roots, xl, xu)
    xs = np.linspace(x_min, x_max, 800)
    ys = _safe_eval(func, xs)

    ax.plot(xs, ys, color=_CYAN, linewidth=2, label="f(x)", zorder=3)
    ax.axhline(0, color=_MUTED, linewidth=0.8, linestyle="--", zorder=2)
    ax.axvline(0, color=_MUTED, linewidth=0.8, linestyle="--", zorder=2)

    # Plot all roots
    all_roots = []
    if roots:
        all_roots = roots
    elif root is not None:
        all_roots = [root]

    for i, r in enumerate(all_roots):
        col = _ROOT_COLORS[i % len(_ROOT_COLORS)]
        try:
            yr = func(r)
        except Exception:
            yr = 0
        ax.scatter([r], [yr], s=90, color=col, zorder=5,
                   label=f"Root ≈ {r:.4f}")
        ax.axvline(r, color=col, linewidth=0.8, linestyle=":", alpha=0.6, zorder=2)

    ax.set_xlabel("x", color=_MUTED, fontsize=9)
    ax.set_ylabel("f(x)", color=_MUTED, fontsize=9)
    ax.set_title("Function Graph", color=_TEXT, fontsize=10, pad=8)
    ax.tick_params(colors=_MUTED, labelsize=8)
    for spine in ax.spines.values():
        spine.set_edgecolor(_MUTED)
        spine.set_linewidth(0.6)
    ax.set_facecolor(_BG_GRID)
    ax.grid(True, color=_MUTED, alpha=0.18, linewidth=0.5)

    if all_roots:
        ax.legend(fontsize=8, facecolor=_BG_PANEL, edgecolor=_MUTED,
                  labelcolor=_TEXT, loc="best")


# ── Interactive graph widget ────────────────────────────────────────────────
class InteractiveGraph:
    """
    Embeds a Matplotlib figure in a tkinter Frame with full interactivity:
      - Mouse-wheel zoom
      - Click-and-drag pan
      - Reset View button
      - Coordinate status bar
    """

    def __init__(self, parent, bg_color=_BG_PANEL):
        self.parent    = parent
        self.bg_color  = bg_color
        self.func      = None
        self.roots     = []
        self._pan_x    = None
        self._pan_ylim = None
        self._pan_xlim = None
        self._x_min = -10
        self._x_max =  10

        self._build_toolbar(parent)
        self._build_canvas(parent)
        self._build_statusbar(parent)
        self._connect_events()

    # ── Layout ──────────────────────────────────────────────────────────────
    def _build_toolbar(self, parent):
        bar = tk.Frame(parent, bg=self.bg_color)
        bar.pack(fill="x", padx=2, pady=(4, 0))

        reset_btn = tk.Button(
            bar, text="⌖  Reset View",
            bg="#1E3A2F", fg=_ACCENT,
            font=("Segoe UI", 9, "bold"),
            relief="flat", padx=10, pady=4,
            cursor="hand2",
            command=self.reset_view
        )
        reset_btn.pack(side="right", padx=6)

        self._coord_label = tk.Label(
            bar, text="", bg=self.bg_color, fg=_MUTED,
            font=("Consolas", 9)
        )
        self._coord_label.pack(side="right", padx=10)

    def _build_canvas(self, parent):
        self.fig = Figure(facecolor=self.bg_color, tight_layout=True)
        self.ax  = self.fig.add_subplot(111, facecolor=_BG_GRID)

        self.canvas = FigureCanvasTkAgg(self.fig, master=parent)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=4, pady=4)

        self._apply_ax_style()
        self.canvas.draw()

    def _build_statusbar(self, parent):
        self._status = tk.Label(
            parent, text="Drag to pan  •  Scroll to zoom",
            bg=self.bg_color, fg=_MUTED,
            font=("Segoe UI", 8), anchor="w"
        )
        self._status.pack(fill="x", padx=8, pady=(0, 4))

    # ── Events ──────────────────────────────────────────────────────────────
    def _connect_events(self):
        widget = self.canvas.get_tk_widget()
        widget.bind("<MouseWheel>",   self._on_scroll)        # Windows
        widget.bind("<Button-4>",     self._on_scroll_up)     # Linux scroll up
        widget.bind("<Button-5>",     self._on_scroll_down)   # Linux scroll down
        widget.bind("<ButtonPress-1>",  self._on_pan_start)
        widget.bind("<B1-Motion>",      self._on_pan_drag)
        widget.bind("<ButtonRelease-1>",self._on_pan_end)
        self.canvas.mpl_connect("motion_notify_event", self._on_mouse_move)

    def _on_scroll(self, event):
        factor = 0.85 if event.delta > 0 else 1.18
        self._zoom(factor)

    def _on_scroll_up(self, event):
        self._zoom(0.85)

    def _on_scroll_down(self, event):
        self._zoom(1.18)

    def _zoom(self, factor):
        xlim = self.ax.get_xlim()
        ylim = self.ax.get_ylim()
        xc = (xlim[0] + xlim[1]) / 2
        yc = (ylim[0] + ylim[1]) / 2
        xr = (xlim[1] - xlim[0]) * factor / 2
        yr = (ylim[1] - ylim[0]) * factor / 2
        self.ax.set_xlim(xc - xr, xc + xr)
        self.ax.set_ylim(yc - yr, yc + yr)
        self.canvas.draw_idle()

    def _on_pan_start(self, event):
        self._pan_x    = event.x
        self._pan_xlim = self.ax.get_xlim()
        self._pan_ylim = self.ax.get_ylim()

    def _on_pan_drag(self, event):
        if self._pan_x is None:
            return
        widget = self.canvas.get_tk_widget()
        w = widget.winfo_width()
        xlim = self._pan_xlim
        span = xlim[1] - xlim[0]
        dx_frac = (event.x - self._pan_x) / w
        shift = -dx_frac * span
        self.ax.set_xlim(xlim[0] + shift, xlim[1] + shift)
        self.canvas.draw_idle()

    def _on_pan_end(self, event):
        self._pan_x = None
        self._auto_y_range()
        self.canvas.draw_idle()

    def _on_mouse_move(self, event):
        if event.inaxes == self.ax and event.xdata is not None:
            x = event.xdata
            try:
                y = self.func(x) if self.func else 0.0
                self._coord_label.config(text=f"x = {x:.4f}   f(x) = {y:.4f}")
            except Exception:
                self._coord_label.config(text=f"x = {x:.4f}")
        else:
            self._coord_label.config(text="")

    # ── Public API ───────────────────────────────────────────────────────────
    def plot(self, func, roots=None, xl=None, xu=None):
        """Main entry point: draw the function with optional roots."""
        self.func  = func
        self.roots = roots or []
        self._x_min, self._x_max = _choose_range(
            roots[0] if roots else None, roots, xl, xu
        )
        self._redraw()

    def reset_view(self):
        """Restore original view range."""
        self._redraw()

    def clear(self):
        self.func  = None
        self.roots = []
        self.ax.cla()
        self._apply_ax_style()
        self.canvas.draw_idle()

    # ── Internal draw ────────────────────────────────────────────────────────
    def _redraw(self):
        self.ax.cla()
        self._apply_ax_style()

        if self.func is None:
            self.canvas.draw_idle()
            return

        xs = np.linspace(self._x_min, self._x_max, 900)
        ys = _safe_eval(self.func, xs)

        self.ax.plot(xs, ys, color=_CYAN, linewidth=2.2, label="f(x)", zorder=3)
        self.ax.axhline(0, color=_MUTED, linewidth=0.9, linestyle="--", zorder=2)
        self.ax.axvline(0, color=_MUTED, linewidth=0.9, linestyle="--", zorder=2)

        for i, r in enumerate(self.roots):
            col = _ROOT_COLORS[i % len(_ROOT_COLORS)]
            try:
                yr = float(self.func(r))
            except Exception:
                yr = 0.0
            self.ax.scatter([r], [yr], s=100, color=col, zorder=6,
                            edgecolors="white", linewidths=0.8,
                            label=f"Root ≈ {r:.6f}")
            self.ax.axvline(r, color=col, linewidth=0.9,
                            linestyle=":", alpha=0.55, zorder=2)

        if self.roots:
            self.ax.legend(
                fontsize=8.5, facecolor="#1E293B",
                edgecolor=_MUTED, labelcolor=_TEXT,
                loc="best", framealpha=0.9
            )

        self._auto_y_range()
        self.ax.set_xlim(self._x_min, self._x_max)
        self.canvas.draw_idle()

    def _auto_y_range(self):
        if self.func is None:
            return
        xlim = self.ax.get_xlim()
        xs = np.linspace(xlim[0], xlim[1], 500)
        ys = _safe_eval(self.func, xs)
        finite = ys[np.isfinite(ys)]
        if len(finite) == 0:
            return
        lo, hi = finite.min(), finite.max()
        margin = max((hi - lo) * 0.15, 0.5)
        self.ax.set_ylim(lo - margin, hi + margin)

    def _apply_ax_style(self):
        self.ax.set_facecolor(_BG_GRID)
        self.ax.tick_params(colors=_MUTED, labelsize=8)
        for spine in self.ax.spines.values():
            spine.set_edgecolor(_MUTED)
            spine.set_linewidth(0.6)
        self.ax.set_xlabel("x",    color=_MUTED, fontsize=9)
        self.ax.set_ylabel("f(x)", color=_MUTED, fontsize=9)
        self.ax.set_title("Function Graph", color=_TEXT, fontsize=10, pad=6)
        self.ax.grid(True, color=_MUTED, alpha=0.18, linewidth=0.5, zorder=0)


# ── Utilities ────────────────────────────────────────────────────────────────
def _safe_eval(func, xs: np.ndarray) -> np.ndarray:
    """Vectorized evaluation with NaN for invalid points."""
    ys = np.empty_like(xs, dtype=float)
    for i, xv in enumerate(xs):
        try:
            v = func(float(xv))
            ys[i] = v if np.isfinite(v) else np.nan
        except Exception:
            ys[i] = np.nan
    return ys


def _choose_range(root, roots, xl, xu):
    """Pick a sensible x-axis range."""
    candidates = []
    if root is not None:
        candidates.append(root)
    if roots:
        candidates.extend(roots)
    if xl is not None:
        candidates.append(xl)
    if xu is not None:
        candidates.append(xu)

    if not candidates:
        return -10.0, 10.0

    lo = min(candidates)
    hi = max(candidates)
    span = hi - lo if hi != lo else 2.0
    pad = max(span * 0.6, 3.0)
    return lo - pad, hi + pad