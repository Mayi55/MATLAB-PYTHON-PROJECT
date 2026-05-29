import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
 
from utils.themes import T, FONTS
from utils.parser import parse_function
from utils.plotter import InteractiveGraph
from root_methods.methods import (
    incremental_search, bisection_method, false_position_method,
    newton_raphson_method, secant_method,
    scan_brackets, scout_roots, _is_new_root, _safe_f,
)
from matrix_methods.operations import (
    matrix_addition, matrix_multiplication, matrix_transpose,
    matrix_determinant, matrix_inverse, matrix_power,
    matrix_adjoint, solve_linear_system, format_matrix, parse_equation_form,
)
 
 
class NumericalMethodsGUI:
 
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Numerical Methods & Matrix Calculator")
        self.root.geometry("1440x860")
        self.root.minsize(1100, 700)
        self.root.configure(bg=T["bg_app"])
        self.root.resizable(True, True)
 
        self.matrices_list    = []
        self.matrix_frames    = []
        self.power_entry      = None
        self.matrix_eqn_input = None
        self._graph: InteractiveGraph | None = None
 
        # Multi-root state
        self._scout_results: list[dict] = []      # from scout_roots()
        self._root_input_widgets: list[dict] = [] # per-root entry widgets
        self._root_table_frames:  list[tk.Frame] = []
 
        self._build_styles()
        self._build_header()
        self._build_tab_bar()
        self._build_content_area()
        self.show_root_finding_view()
 
    # ═══════════════════════════════════════════════════════════════
    # STYLES
    # ═══════════════════════════════════════════════════════════════
    def _build_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Styled.Treeview",
            background=T["bg_panel"], foreground=T["text_soft"],
            rowheight=26, fieldbackground=T["bg_panel"], font=FONTS["mono_s"])
        style.configure("Styled.Treeview.Heading",
            background=T["bg_card"], foreground=T["accent"],
            font=("Segoe UI", 9, "bold"), relief="flat", padding=(4, 5))
        style.map("Styled.Treeview",
            background=[("selected", T["accent_dk"])],
            foreground=[("selected", "#0F172A")])
        style.configure("Results.Treeview",
            background="#0F2A1A", foreground="#A7F3D0",
            rowheight=26, fieldbackground="#0F2A1A", font=FONTS["mono_s"])
        style.configure("Results.Treeview.Heading",
            background="#1E3A2F", foreground=T["accent"],
            font=("Segoe UI", 9, "bold"), relief="flat", padding=(4, 5))
        style.map("Results.Treeview",
            background=[("selected", T["accent_dk"])],
            foreground=[("selected", "#0F172A")])
        self.root.option_add("*TCombobox*Listbox.background",       T["bg_panel"])
        self.root.option_add("*TCombobox*Listbox.foreground",       T["text"])
        self.root.option_add("*TCombobox*Listbox.selectBackground", T["accent_dk"])
        style.configure("TCombobox",
            fieldbackground=T["bg_input"], background=T["bg_input"],
            foreground=T["text"], arrowcolor=T["text_muted"],
            bordercolor=T["border_hi"], relief="flat")
        style.map("TCombobox",
            fieldbackground=[("readonly", T["bg_input"])],
            foreground=[("readonly", T["text"])])
 
    # ═══════════════════════════════════════════════════════════════
    # HEADER / TABS
    # ═══════════════════════════════════════════════════════════════
    def _build_header(self):
        bar = tk.Frame(self.root, bg=T["bg_panel"], height=54)
        bar.pack(fill="x"); bar.pack_propagate(False)
        tk.Frame(bar, bg=T["accent"], width=4).pack(side="left", fill="y")
        tk.Label(bar, text="  Numerical Methods & Matrix Calculator",
                 bg=T["bg_panel"], fg=T["text"], font=FONTS["title"]
                 ).pack(side="left", padx=12)
        tk.Frame(self.root, bg=T["border"], height=1).pack(fill="x")
 
    def _build_tab_bar(self):
        bar = tk.Frame(self.root, bg=T["bg_panel"], height=46)
        bar.pack(fill="x"); bar.pack_propagate(False)
        inner = tk.Frame(bar, bg=T["bg_panel"])
        inner.pack(side="left", padx=20, pady=8)
        self.root_btn = tk.Button(inner, text="Root Finding", font=FONTS["btn"],
            relief="flat", bd=0, padx=18, pady=6, cursor="hand2",
            command=self.show_root_finding_view)
        self.root_btn.pack(side="left", padx=(0, 6))
        self.matrix_btn = tk.Button(inner, text="Matrix Calculator", font=FONTS["btn"],
            relief="flat", bd=0, padx=18, pady=6, cursor="hand2",
            command=self.show_matrix_view)
        self.matrix_btn.pack(side="left")
        self._set_tab_active("root")
        tk.Frame(self.root, bg=T["border"], height=1).pack(fill="x")
 
    def _set_tab_active(self, which):
        if which == "root":
            self.root_btn.config(bg=T["accent"],   fg="#0F172A")
            self.matrix_btn.config(bg=T["bg_card"], fg=T["text_muted"])
        else:
            self.matrix_btn.config(bg=T["accent"],  fg="#0F172A")
            self.root_btn.config(bg=T["bg_card"],   fg=T["text_muted"])
 
    def _build_content_area(self):
        self.content = tk.Frame(self.root, bg=T["bg_app"])
        self.content.pack(fill="both", expand=True)
 
    def _clear_content(self):
        self._graph = None
        for w in self.content.winfo_children():
            w.destroy()
 
    def show_root_finding_view(self):
        self._set_tab_active("root")
        self._build_root_finding_ui()
 
    def show_matrix_view(self):
        self._set_tab_active("matrix")
        self._build_matrix_ui()
 
    # ═══════════════════════════════════════════════════════════════
    # ROOT FINDING — MAIN LAYOUT
    # ═══════════════════════════════════════════════════════════════
    def _build_root_finding_ui(self):
        self._clear_content()
        self._scout_results       = []
        self._root_input_widgets  = []
        self._root_table_frames   = []
 
        body = tk.Frame(self.content, bg=T["bg_app"])
        body.pack(fill="both", expand=True, padx=16, pady=14)
 
        # ── LEFT PANEL (scrollable) ───────────────────────────────
        left_outer = tk.Frame(body, bg=T["bg_panel"], width=320)
        left_outer.pack(side="left", fill="y", padx=(0, 12))
        left_outer.pack_propagate(False)
 
        left_vsb = tk.Scrollbar(left_outer, orient="vertical",
                                bg=T["bg_card"], troughcolor=T["bg_panel"])
        left_vsb.pack(side="right", fill="y")
        left_canvas = tk.Canvas(left_outer, bg=T["bg_panel"],
                                highlightthickness=0,
                                yscrollcommand=left_vsb.set)
        left_canvas.pack(side="left", fill="both", expand=True)
        left_vsb.config(command=left_canvas.yview)
 
        self.left = tk.Frame(left_canvas, bg=T["bg_panel"])
        lwin = left_canvas.create_window((0, 0), window=self.left, anchor="nw")
 
        self.left.bind("<Configure>",
            lambda e: left_canvas.configure(
                scrollregion=left_canvas.bbox("all")))
        left_canvas.bind("<Configure>",
            lambda e: left_canvas.itemconfig(lwin, width=e.width))
        left_canvas.bind("<MouseWheel>",
            lambda e: left_canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        self.left.bind("<MouseWheel>",
            lambda e: left_canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
 
        self._build_left_panel()
 
        # ── RIGHT PANEL (scrollable) ──────────────────────────────
        right_outer = tk.Frame(body, bg=T["bg_app"])
        right_outer.pack(side="left", fill="both", expand=True)
 
        right_vsb = tk.Scrollbar(right_outer, orient="vertical",
                                 bg=T["bg_card"], troughcolor=T["bg_panel"])
        right_vsb.pack(side="right", fill="y")
        right_canvas = tk.Canvas(right_outer, bg=T["bg_app"],
                                 highlightthickness=0,
                                 yscrollcommand=right_vsb.set)
        right_canvas.pack(side="left", fill="both", expand=True)
        right_vsb.config(command=right_canvas.yview)
 
        self.right = tk.Frame(right_canvas, bg=T["bg_app"])
        rwin = right_canvas.create_window((0, 0), window=self.right, anchor="nw")
 
        self.right.bind("<Configure>",
            lambda e: right_canvas.configure(
                scrollregion=right_canvas.bbox("all")))
        right_canvas.bind("<Configure>",
            lambda e: right_canvas.itemconfig(rwin, width=e.width))
        right_canvas.bind("<MouseWheel>",
            lambda e: right_canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        self.right.bind("<MouseWheel>",
            lambda e: right_canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
 
        self._right_canvas = right_canvas
        self._build_right_panel()
 
    # ─────────────────────────────────────────────────────────────
    # LEFT PANEL — static top section + dynamic root sections
    # ─────────────────────────────────────────────────────────────
    def _build_left_panel(self):
        left = self.left
        pad  = {"padx": 16, "pady": 4}
 
        # Header
        ph = tk.Frame(left, bg=T["bg_panel"])
        ph.pack(fill="x", padx=16, pady=(16, 8))
        tk.Label(ph, text="Configuration", bg=T["bg_panel"],
                 fg=T["text_muted"], font=FONTS["label"]).pack(anchor="w")
        tk.Frame(ph, bg=T["border"], height=1).pack(fill="x", pady=(6, 0))
 
        # Method
        self._lbl(left, "Method", **pad)
        self.method_var = tk.StringVar()
        self.method_combo = ttk.Combobox(left, textvariable=self.method_var,
            state="readonly", width=32,
            values=["Incremental", "Bisection", "False Position",
                    "Newton-Raphson", "Secant"])
        self.method_combo.pack(**pad)
        self.method_combo.current(0)
        self.method_combo.bind("<<ComboboxSelected>>", self._on_method_change)
 
        # Equation
        self._lbl(left, "Equation  f(x)", **pad)
        self.eq_entry = self._entry(left, mono=True, width=32)
        self.eq_entry.pack(**pad)
        tk.Label(left,
                 text="e.g.  x**3-x-1  |  sin(x)  |  x**4-10*x**2+9",
                 bg=T["bg_panel"], fg=T["text_muted"],
                 font=("Segoe UI", 8), wraplength=270, justify="left"
                 ).pack(anchor="w", padx=16, pady=(0, 4))
 
        # Search range — label changes per method
        tk.Frame(left, bg=T["border"], height=1).pack(fill="x", padx=16, pady=4)

        self.range_label = tk.Label(
            left,
            bg=T["bg_panel"],
            fg=T["text_muted"],
            font=FONTS["label"]
        )
        self.range_label.pack(anchor="w", padx=16, pady=(4, 2))

        # Interval row (xl + xu)
        self.range_interval_frame = tk.Frame(left, bg=T["bg_panel"])
        self.range_interval_frame.pack(fill="x", padx=16, pady=4)

        cl = tk.Frame(self.range_interval_frame, bg=T["bg_panel"])
        cl.pack(side="left", expand=True, fill="x", padx=(0, 6))

        cr = tk.Frame(self.range_interval_frame, bg=T["bg_panel"])
        cr.pack(side="left", expand=True, fill="x")

        self.range_xl_lbl = tk.Label(
            cl,
            bg=T["bg_panel"],
            fg=T["text_soft"],
            font=FONTS["body"]
        )
        self.range_xl_lbl.pack(anchor="w")

        self.range_xl = self._entry(cl, mono=True, width=12)
        self.range_xl.pack(fill="x", pady=(3, 0))

        self.range_xu_lbl = tk.Label(
            cr,
            bg=T["bg_panel"],
            fg=T["text_soft"],
            font=FONTS["body"]
        )
        self.range_xu_lbl.pack(anchor="w")

        self.range_xu = self._entry(cr, mono=True, width=12)
        self.range_xu.pack(fill="x", pady=(3, 0))

        # Single xi row — Newton-Raphson only
        self.range_xi_frame = tk.Frame(left, bg=T["bg_panel"])
        self.range_xi_frame.pack(fill="x", padx=16, pady=4)

        tk.Label(
            self.range_xi_frame,
            text="xi  (initial guess / scan center)",
            bg=T["bg_panel"],
            fg=T["text_soft"],
            font=FONTS["body"]
        ).pack(anchor="w")

        self.range_xi = self._entry(self.range_xi_frame, mono=True, width=32)
        self.range_xi.pack(fill="x", pady=(3, 0))

        self.range_xi_frame.pack_forget()
 
        # Incremental-only Δx row
        self.dx_frame = tk.Frame(left, bg=T["bg_panel"])
        self.dx_frame.pack(fill="x", padx=16, pady=4)
        tk.Label(self.dx_frame, text="Δx  (step size)", bg=T["bg_panel"],
                 fg=T["text_soft"], font=FONTS["body"]).pack(anchor="w")
        self.dx_entry = self._entry(self.dx_frame, mono=True, width=32)
        self.dx_entry.pack(fill="x", pady=(3, 0))
        self.dx_frame.pack_forget()   # hidden until Incremental selected
 
       # Detect Roots button — separator already above from dx_frame area
        self.detect_separator = tk.Frame(left, bg=T["border"], height=1)
        self.detect_separator.pack(fill="x", padx=16, pady=6)

        self.detect_btn = tk.Button(left, text="🔍  Detect Roots",
            bg=T["bg_card"], fg=T["text_soft"], font=FONTS["btn"],
            relief="flat", pady=7, cursor="hand2",
            command=self._on_detect_roots)
        self.detect_btn.pack(fill="x", padx=16, pady=(0, 4))
        self._hover(self.detect_btn, T["bg_card"], T["bg_panel"])

        # Detected roots info badge
        self.detect_info = tk.Label(left, text="",
            bg=T["bg_panel"], fg=T["text_muted"],
            font=("Segoe UI", 9), wraplength=270, justify="left")
        self.detect_info.pack(anchor="w", padx=16, pady=(0, 4))

        # ── Dynamic per-root input sections ──────────────────────
        self.roots_section_frame = tk.Frame(left, bg=T["bg_panel"])
        self.roots_section_frame.pack(fill="x")
 
        # ── Tolerance / Max Iter ─────────────────────────────────
        self.tol_separator = tk.Frame(left, bg=T["border"], height=1)
        self.tol_separator.pack(fill="x", padx=16, pady=6)
        row3 = tk.Frame(left, bg=T["bg_panel"])
        row3.pack(fill="x", padx=16, pady=4)
        col3 = tk.Frame(row3, bg=T["bg_panel"])
        col3.pack(side="left", expand=True, fill="x", padx=(0, 6))
        col4 = tk.Frame(row3, bg=T["bg_panel"])
        col4.pack(side="left", expand=True, fill="x")
        tk.Label(col3, text="Tolerance", bg=T["bg_panel"],
                 fg=T["text_soft"], font=FONTS["body"]).pack(anchor="w")
        self.tolerance_entry = self._entry(col3, mono=True, width=12)
        self.tolerance_entry.insert(0, "0.0001")
        self.tolerance_entry.pack(fill="x", pady=(3, 0))
        tk.Label(col4, text="Max Iter", bg=T["bg_panel"],
                 fg=T["text_soft"], font=FONTS["body"]).pack(anchor="w")
        self.max_iter_entry = self._entry(col4, mono=True, width=12)
        self.max_iter_entry.insert(0, "100")
        self.max_iter_entry.pack(fill="x", pady=(3, 0))
 
        tk.Frame(left, bg=T["border"], height=1).pack(fill="x", padx=16, pady=8)
 
        # Solve / Clear buttons
        btn_row = tk.Frame(left, bg=T["bg_panel"])
        btn_row.pack(fill="x", padx=16, pady=(0, 8))
        solve_btn = tk.Button(btn_row, text="▶  Solve",
            bg=T["accent"], fg="#0F172A", font=FONTS["btn"],
            relief="flat", pady=9, cursor="hand2", command=self._on_solve)
        solve_btn.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self._hover(solve_btn, T["accent"], T["accent_dk"])
        tk.Button(btn_row, text="✕  Clear",
            bg=T["bg_card"], fg=T["text_muted"], font=FONTS["btn"],
            relief="flat", pady=9, cursor="hand2",
            command=self._clear_all
            ).pack(side="left", fill="x", expand=True)
 
        # Status card
        res_card = tk.Frame(left, bg=T["bg_card"], pady=10, padx=14)
        res_card.pack(fill="x", padx=16, pady=(4, 16))
        r1 = tk.Frame(res_card, bg=T["bg_card"])
        r1.pack(fill="x", pady=(0, 6))
        tk.Label(r1, text="Root(s) found", bg=T["bg_card"],
                 fg=T["text_muted"], font=("Segoe UI", 9)).pack(side="left")
        self.result_label = tk.Label(r1, text="—", bg=T["bg_card"],
                                     fg=T["accent"],
                                     font=("Consolas", 10, "bold"),
                                     wraplength=200, justify="right")
        self.result_label.pack(side="right")
        r2 = tk.Frame(res_card, bg=T["bg_card"])
        r2.pack(fill="x")
        tk.Label(r2, text="Status", bg=T["bg_card"],
                 fg=T["text_muted"], font=("Segoe UI", 9)).pack(side="left")
        self.status_label = tk.Label(r2, text="Waiting",
            bg="#1E3A2F", fg=T["accent"],
            font=("Segoe UI", 9, "bold"), padx=10, pady=2)
        self.status_label.pack(side="right")
 
        self._on_method_change()
 
    # ─────────────────────────────────────────────────────────────
    # RIGHT PANEL — results area rebuilt on each solve
    # ─────────────────────────────────────────────────────────────
    def _build_right_panel(self):
        right = self.right
 
        # placeholder iteration table area (rebuilt on solve)
        self.tables_area = tk.Frame(right, bg=T["bg_app"])
        self.tables_area.pack(fill="x", pady=(0, 8))
 
        # Results summary table
        res_wrap = tk.Frame(right, bg="#371A47")
        res_wrap.pack(fill="x", pady=(0, 8))
        res_head = tk.Frame(res_wrap, bg="#280F2A")
        res_head.pack(fill="x", padx=14, pady=(10, 4))
        tk.Label(res_head, text="RESULTS", bg="#230F2A",
                 fg=T["accent"], font=FONTS["label"]).pack(side="left")
        self.results_frame = tk.Frame(res_wrap, bg="#240F2A", height=120)
        self.results_frame.pack(fill="x", padx=14, pady=(0, 10))
        self.results_frame.pack_propagate(False)
 
        # Graph
        graph_wrap = tk.Frame(right, bg=T["bg_panel"])
        graph_wrap.pack(fill="x", pady=(0, 14))
        gh = tk.Frame(graph_wrap, bg=T["bg_panel"])
        gh.pack(fill="x", padx=14, pady=(12, 4))
        tk.Label(gh, text="FUNCTION GRAPH", bg=T["bg_panel"],
                 fg=T["text_muted"], font=FONTS["label"]).pack(side="left")
        self.graph_frame = tk.Frame(graph_wrap, bg=T["bg_panel"], height=430)
        self.graph_frame.pack(fill="x", padx=14, pady=(0, 14))
        self.graph_frame.pack_propagate(False)
        self._graph = InteractiveGraph(self.graph_frame, bg_color=T["bg_panel"])
 
    # ═══════════════════════════════════════════════════════════════
    # METHOD CHANGE
    # ═══════════════════════════════════════════════════════════════
    def _on_method_change(self, event=None):
        method = self.method_var.get()
        if not hasattr(self, 'detect_btn'):
            return

        # Reset both views first (important to avoid stacking UI states)
        self.range_xi_frame.pack_forget()
        self.range_interval_frame.pack_forget()
        self.dx_frame.pack_forget()

        self.detect_btn.pack_forget()
        self.detect_info.pack_forget()
        self.roots_section_frame.pack_forget()

        # ── Incremental ─────────────────────────────
        if method == "Incremental":
            self.range_label.config(
                text="Search Range  (for root detection)"
            )

            # Hide xu, rename xl
            self.range_xu.pack_forget()
            self.range_xu_lbl.pack_forget()
            self.range_xl_lbl.config(text="xl (start)")

            # Show interval frame (only xl visible)
            self.range_interval_frame.pack(fill="x", padx=16, pady=4)

            # dx right after xl section
            self.dx_frame.pack(fill="x", padx=16, pady=4)

            self._clear_root_sections()

        # ── Newton ─────────────────────────────
        elif method == "Newton-Raphson":
            self.range_label.config(
                text="Search Center  (for root detection)"
            )

            self.range_xi_frame.pack(fill="x", padx=16, pady=4)

            self.detect_btn.pack(fill="x", padx=16, pady=(0, 4))
            self.detect_info.pack(anchor="w", padx=16, pady=(0, 4))
            self.roots_section_frame.pack(fill="x")

        # ── Others ─────────────────────────────
        # ── Others ─────────────────────────────
        else:
            self.range_label.config(
                text="Search Range  (for root detection)"
            )

            # restore xu visibility
            self.range_xu_lbl.pack(anchor="w")
            self.range_xu.pack(fill="x", pady=(3, 0))

            if method == "Secant":
                self.range_xl_lbl.config(text="x(i-1)  first guess")
                self.range_xu_lbl.config(text="xi  second guess")
            else:
                self.range_xl_lbl.config(text="xl (from)")
                self.range_xu_lbl.config(text="xu (to)")

            self.range_interval_frame.pack(fill="x", padx=16, pady=4)

            self.detect_btn.pack(fill="x", padx=16, pady=(0, 4))
            self.detect_info.pack(anchor="w", padx=16, pady=(0, 4))
            self.roots_section_frame.pack(fill="x")

        self._scout_results = []
        self._clear_root_sections()

    # ═══════════════════════════════════════════════════════════════
    # ROOT DETECTION
    # ═══════════════════════════════════════════════════════════════
    def _on_detect_roots(self):
        equation = self.eq_entry.get().strip()
        method   = self.method_var.get()
 
        if not equation:
            messagebox.showwarning("Missing Input", "Enter an equation first.")
            return
 
        try:
            if method == "Newton-Raphson":
                xi_str = self.range_xi.get().strip()

                if not xi_str:
                    messagebox.showwarning(
                        "Missing Input",
                        "Enter xi (initial guess)."
                    )
                    return

                xi_val = float(xi_str)

                # Scan around xi
                xl = xi_val - 10
                xu = xi_val + 10

            else:
                xl_str = self.range_xl.get().strip()
                xu_str = self.range_xu.get().strip()

                if not xl_str or not xu_str:
                    messagebox.showwarning(
                        "Missing Input",
                        "Enter search range xl and xu."
                    )
                    return

                xl = float(xl_str)
                xu = float(xu_str)

                if xl >= xu:
                    messagebox.showwarning(
                        "Invalid Range",
                        "xl must be less than xu."
                    )
                    return

            func, _ = parse_function(equation)
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return
 
        try:
            results = scout_roots(func, xl, xu, method=method)
            # ADD THIS:
            print(f"DEBUG: xl={xl}, xu={xu}")
            print(f"DEBUG: results={results}")
            from root_methods.methods import scan_brackets
            brackets = scan_brackets(func, xl, xu, scan_points=4000)
            print(f"DEBUG: brackets={brackets}")
            print(f"DEBUG: f(1)={func(1)}, f(2)={func(2)}, f(3)={func(3)}, f(4)={func(4)}")
        except Exception as e:
            messagebox.showerror("Scout Error", str(e))
            return
 
        self._scout_results = results
        self._clear_root_sections()
 
        if not results:
            self.detect_info.config(
                text="No roots detected in this range.",
                fg=T["accent_red"])
            return
 
        n = len(results)
        self.detect_info.config(
            text=f"Detected Roots: {n}  (from incremental scan)",
            fg=T["accent"])
 
        self._root_input_widgets = []
        for i, r in enumerate(results):
            self._build_root_input_section(i, r, method)
 
    def _build_root_input_section(self, idx: int, scout: dict, method: str):
        """Build one per-root input card in the left panel."""
        parent = self.roots_section_frame
        est    = scout['estimated_root']
        sug    = scout['suggested']
 
        # Card frame
        card = tk.Frame(parent, bg=T["bg_card"],
                        highlightbackground=T["accent"],
                        highlightthickness=1)
        card.pack(fill="x", padx=16, pady=(4, 0))
 
        # Header row
        header = tk.Frame(card, bg=T["bg_card"])
        header.pack(fill="x", padx=10, pady=(8, 4))
 
        color = ["#E74C3C", "#2ECC71", "#3498DB", "#F39C12",
                 "#9B59B6", "#1ABC9C"][idx % 6]
        tk.Frame(header, bg=color, width=10, height=10).pack(
            side="left", padx=(0, 6))
        tk.Label(header, text=f"Root {idx+1} ≈ {est}",
                 bg=T["bg_card"], fg=T["accent"],
                 font=("Consolas", 10, "bold")).pack(side="left")
        tk.Label(header, text="detected",
                 bg="#1E3A2F", fg=T["accent"],
                 font=("Segoe UI", 8), padx=6, pady=2).pack(side="right")
 
        # Suggested label
        if method in ("Bisection", "False Position"):
            hint = f"Suggested: {sug['xl']} to {sug['xu']}"
        elif method == "Newton-Raphson":
            hint = f"Suggested xi: {sug['xi']}"
        else:
            hint = f"Suggested: {sug['x_prev']} to {sug['x_curr']}"
 
        tk.Label(card, text=hint,
                 bg=T["bg_card"], fg=T["text_muted"],
                 font=("Segoe UI", 8)).pack(anchor="w", padx=10, pady=(0, 6))
 
        # Input fields pre-filled from scout, editable by user
        widgets = {}
        fields_row = tk.Frame(card, bg=T["bg_card"])
        fields_row.pack(fill="x", padx=10, pady=(0, 10))
 
        if method in ("Bisection", "False Position"):
            c1 = tk.Frame(fields_row, bg=T["bg_card"])
            c1.pack(side="left", expand=True, fill="x", padx=(0, 6))
            c2 = tk.Frame(fields_row, bg=T["bg_card"])
            c2.pack(side="left", expand=True, fill="x")
 
            tk.Label(c1, text="xl:", bg=T["bg_card"],
                     fg=T["text_soft"], font=FONTS["body"]).pack(anchor="w")
            e_xl = self._entry(c1, mono=True, width=10)
            e_xl.insert(0, str(sug['xl']))
            e_xl.pack(fill="x", pady=(2, 0))
 
            tk.Label(c2, text="xu:", bg=T["bg_card"],
                     fg=T["text_soft"], font=FONTS["body"]).pack(anchor="w")
            e_xu = self._entry(c2, mono=True, width=10)
            e_xu.insert(0, str(sug['xu']))
            e_xu.pack(fill="x", pady=(2, 0))
 
            widgets = {'xl': e_xl, 'xu': e_xu}
 
        elif method == "Newton-Raphson":
            tk.Label(fields_row, text="xi:", bg=T["bg_card"],
                     fg=T["text_soft"], font=FONTS["body"]).pack(anchor="w")
            e_xi = self._entry(fields_row, mono=True, width=22)
            e_xi.insert(0, str(sug['xi']))
            e_xi.pack(fill="x", pady=(2, 0))
            widgets = {'xi': e_xi}
 
        elif method == "Secant":
            c1 = tk.Frame(fields_row, bg=T["bg_card"])
            c1.pack(side="left", expand=True, fill="x", padx=(0, 6))
            c2 = tk.Frame(fields_row, bg=T["bg_card"])
            c2.pack(side="left", expand=True, fill="x")
 
            tk.Label(c1, text="x(i-1):", bg=T["bg_card"],
                     fg=T["text_soft"], font=FONTS["body"]).pack(anchor="w")
            e_xp = self._entry(c1, mono=True, width=10)
            e_xp.insert(0, str(sug['x_prev']))
            e_xp.pack(fill="x", pady=(2, 0))
 
            tk.Label(c2, text="xi:", bg=T["bg_card"],
                     fg=T["text_soft"], font=FONTS["body"]).pack(anchor="w")
            e_xc = self._entry(c2, mono=True, width=10)
            e_xc.insert(0, str(sug['x_curr']))
            e_xc.pack(fill="x", pady=(2, 0))
 
            widgets = {'x_prev': e_xp, 'x_curr': e_xc}
 
        self._root_input_widgets.append(widgets)
 
    def _clear_root_sections(self):
        for w in self.roots_section_frame.winfo_children():
            w.destroy()
        self._root_input_widgets = []
 
    # ═══════════════════════════════════════════════════════════════
    # SOLVE
    # ═══════════════════════════════════════════════════════════════
    def _on_solve(self):
        try:
            equation = self.eq_entry.get().strip()
            method   = self.method_var.get()
            tol      = float(self.tolerance_entry.get().strip() or "0.0001")
            max_iter = int(self.max_iter_entry.get().strip() or "100")
 
            if not equation:
                messagebox.showwarning("Missing Input",
                                       "Please enter an equation f(x).")
                return
 
            func, derivative = parse_function(equation)
 
            # ── INCREMENTAL ───────────────────────────────────────
            if method == "Incremental":
                xl_str = self.range_xl.get().strip()
                dx_str = self.dx_entry.get().strip()

                if not xl_str or not dx_str:
                    messagebox.showwarning("Missing Input", "Enter xl and Δx.")
                    return

                try:
                    xl = float(xl_str)
                    dx = float(dx_str)
                except ValueError:
                    messagebox.showerror("Invalid Input", "xl and Δx must be numbers.")
                    return

                result = incremental_search(func, xl, dx, tol, max_iter)
            
                result = incremental_search(func, xl, dx, tol, max_iter)
                self._rebuild_tables_area()
                self._show_single_iter_table(
                    "Incremental Search — Iteration Table",
                    result["columns"], result["table"])
 
                roots_data = result.get("roots_found", [])
                root_vals  = [r for r, _ in roots_data]
                results_rows = [
                    (i+1, f"{r:.8f}", it, "Incremental")
                    for i, (r, it) in enumerate(roots_data)
                ]
                self._show_results_table(results_rows)
 
                if root_vals:
                    plot_xl = min(xl, min(root_vals)) - 2
                    plot_xu = max(root_vals) + 2
                else:
                    plot_xl = xl
                    plot_xu = xl + dx * max_iter
                self._graph.plot(func, roots=root_vals, xl=plot_xl, xu=plot_xu)
 
                if root_vals:
                    self.result_label.config(
                        text="\n".join(f"Root {i+1}: {r:.6f}"
                                       for i, r in enumerate(root_vals)))
                    self.status_label.config(
                        text=f"{len(root_vals)} root(s) found ✓",
                        bg="#1E3A2F", fg=T["accent"])
                else:
                    self.result_label.config(text="No roots found")
                    self.status_label.config(
                        text="No sign change detected",
                        bg="#3B1A1A", fg=T["accent_red"])
                return
 
            # ── BRACKETING / OPEN METHODS ─────────────────────────
            # Require root detection first if no scout results yet
           # Read graph/search range depending on method
            if method == "Newton-Raphson":
                xi_str = self.range_xi.get().strip()

                if not xi_str:
                    messagebox.showwarning(
                        "Missing Input",
                        "Enter xi (initial guess), then click Detect Roots."
                    )
                    return

                xl_user = float(xi_str) - 10
                xu_user = float(xi_str) + 10

            else:
                xl_str = self.range_xl.get().strip()
                xu_str = self.range_xu.get().strip()

                if not xl_str or not xu_str:
                    messagebox.showwarning(
                        "Missing Input",
                        "Enter search range xl and xu, then click Detect Roots."
                    )
                    return

                xl_user = float(xl_str)
                xu_user = float(xu_str)
 
            # Auto-detect if user skipped the Detect button
            if not self._scout_results:
                self._on_detect_roots()
                if not self._scout_results:
                    self.result_label.config(text="No roots found")
                    self.status_label.config(
                        text="No roots detected in range",
                        bg="#3B1A1A", fg=T["accent_red"])
                    return
 
            # Collect inputs from per-root widgets
            # Fall back to suggested values if widgets are somehow missing
            run_configs = []
            for i, (scout, widgets) in enumerate(
                    zip(self._scout_results, self._root_input_widgets)):
                try:
                    if method in ("Bisection", "False Position"):
                        xl_v = float(widgets['xl'].get().strip())
                        xu_v = float(widgets['xu'].get().strip())
                        run_configs.append({'xl': xl_v, 'xu': xu_v})
                    elif method == "Newton-Raphson":
                        xi_v = float(widgets['xi'].get().strip())
                        run_configs.append({'xi': xi_v})
                    elif method == "Secant":
                        xp_v = float(widgets['x_prev'].get().strip())
                        xc_v = float(widgets['x_curr'].get().strip())
                        run_configs.append({'x_prev': xp_v, 'x_curr': xc_v})
                except (ValueError, KeyError):
                    # fallback to suggested
                    run_configs.append(scout['suggested'])
 
            # Run method on each root independently
            self._rebuild_tables_area()
            all_roots    = []
            seen_roots:  list[float] = []
            results_rows = []
 
            for i, (cfg, scout) in enumerate(
                    zip(run_configs, self._scout_results)):
                try:
                    res = self._run_method(
                        method, func, derivative, cfg,
                        tol, max_iter, xl_user, xu_user)
 
                    r = res['root']
 
                    # Validate root
                    fr = _safe_f(func, r)
                    if fr is None or abs(fr) > tol * 1000:
                        continue
                    if not _is_new_root(r, seen_roots, tol):
                        continue
                    seen_roots.append(r)
 
                    color = ["#E74C3C", "#2ECC71", "#3498DB",
                             "#F39C12", "#9B59B6", "#1ABC9C"][i % 6]
                    self._show_single_iter_table(
                        f"Root {len(all_roots)+1} — Iteration Table"
                        f"   x ≈ {r:.4f}",
                        res['columns'], res['table'],
                        accent=color)
 
                    all_roots.append(r)
                    results_rows.append((
                        len(all_roots),
                        f"{r:.8f}",
                        res['found_iter'],
                        method,
                    ))
                except Exception as e:
                    print(f"[Root {i+1} error]: {e}")
                    continue
 
            if not all_roots:
                self.result_label.config(text="No valid roots computed")
                self.status_label.config(text="All roots failed",
                                         bg="#3B1A1A", fg=T["accent_red"])
                return
 
            self._show_results_table(results_rows)
            self._graph.plot(func, roots=all_roots,
                             xl=xl_user, xu=xu_user)
            self.result_label.config(
                text="\n".join(f"Root {i+1}: {r:.6f}"
                               for i, r in enumerate(all_roots)))
            self.status_label.config(
                text=f"{len(all_roots)} root(s) found ✓",
                bg="#1E3A2F", fg=T["accent"])
 
            # Scroll right panel to top
            self._right_canvas.yview_moveto(0)
 
        except ValueError as exc:
            self._show_error(str(exc))
        except Exception as exc:
            self._show_error(f"Unexpected error: {exc}")
 
    def _run_method(self, method, func, derivative, cfg,
                    tol, max_iter, xl_user, xu_user):
        """Dispatch to the correct method function."""
        if method == "Bisection":
            return bisection_method(
                func, cfg['xl'], cfg['xu'], tol, max_iter,
                user_xl=xl_user, user_xu=xu_user)
        elif method == "False Position":
            return false_position_method(
                func, cfg['xl'], cfg['xu'], tol, max_iter,
                user_xl=xl_user, user_xu=xu_user)
        elif method == "Newton-Raphson":
            return newton_raphson_method(
                func, derivative, cfg['xi'], tol, max_iter)
        elif method == "Secant":
            return secant_method(
                func, cfg['x_prev'], cfg['x_curr'], tol, max_iter,
                user_xl=xl_user, user_xu=xu_user)
        else:
            raise ValueError(f"Unknown method: {method}")
 
    # ═══════════════════════════════════════════════════════════════
    # DYNAMIC TABLE AREA
    # ═══════════════════════════════════════════════════════════════
    def _rebuild_tables_area(self):
        for w in self.tables_area.winfo_children():
            w.destroy()
 
    def _show_single_iter_table(self, title: str, columns, data,
                                accent: str = None):
        """Add one titled iteration table to the tables_area."""
        if accent is None:
            accent = T["accent"]
 
        wrap = tk.Frame(self.tables_area, bg=T["bg_panel"])
        wrap.pack(fill="x", pady=(0, 8))
 
        head = tk.Frame(wrap, bg=T["bg_panel"])
        head.pack(fill="x", padx=14, pady=(12, 4))
 
        # Colored dot
        tk.Frame(head, bg=accent, width=10, height=10).pack(
            side="left", padx=(0, 6), pady=3)
        tk.Label(head, text=title, bg=T["bg_panel"],
                 fg=T["text_muted"], font=FONTS["label"]).pack(side="left")
 
        tbl_frame = tk.Frame(wrap, bg=T["bg_panel"], height=240)
        tbl_frame.pack(fill="x", padx=14, pady=(0, 10))
        tbl_frame.pack_propagate(False)
 
        self._render_treeview(tbl_frame, columns, data,
                              style="Styled.Treeview")
 
    def _render_treeview(self, parent, columns, data, style):
        if not columns or not data:
            return
        container = tk.Frame(parent, bg=T["bg_panel"])
        container.pack(fill="both", expand=True)
 
        col_w = max(75, min(150, 900 // max(len(columns), 1)))
        tree  = ttk.Treeview(container, columns=columns,
                              show="headings", style=style, height=8)
        for i, col in enumerate(columns):
            tree.heading(col, text=col)
            if i == 0:
                tree.column(col, width=160, anchor="w", minwidth=100)
            else:
                tree.column(col, width=col_w, anchor="center", minwidth=55)
 
        for i, row in enumerate(data):
            is_sep = isinstance(row[0], str) and str(row[0]).startswith("──")
            is_init = isinstance(row[0], str) and "Initial" in str(row[0])
            if is_sep:
                tag = "sep"
            elif is_init:
                tag = "init"
            else:
                tag = "alt" if i % 2 else "norm"
            tree.insert("", "end", values=tuple(row), tags=(tag,))
 
        tree.tag_configure("alt",  background=T["bg_alt_row"])
        tree.tag_configure("norm", background=T["bg_panel"])
        tree.tag_configure("sep",  background="#1E3A2F", foreground=T["accent"])
        tree.tag_configure("init", background="#1A2A3A", foreground="#7DD3FC")
 
        ys = ttk.Scrollbar(container, orient="vertical",   command=tree.yview)
        xs = ttk.Scrollbar(container, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
        ys.pack(side="right",  fill="y")
        xs.pack(side="bottom", fill="x")
        tree.pack(fill="both", expand=True)
 
    # ═══════════════════════════════════════════════════════════════
    # RESULTS TABLE
    # ═══════════════════════════════════════════════════════════════
    def _show_results_table(self, rows):
        for w in self.results_frame.winfo_children():
            w.destroy()
        if not rows:
            return
        columns   = ("Root #", "Root Value", "Iteration Found", "Method")
        container = tk.Frame(self.results_frame, bg="#0F2A1A")
        container.pack(fill="both", expand=True)
        tree = ttk.Treeview(container, columns=columns, show="headings",
                            style="Results.Treeview",
                            height=min(len(rows) + 1, 5))
        widths = [70, 180, 140, 160]
        for col, w in zip(columns, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center", minwidth=60)
        for i, row in enumerate(rows):
            tree.insert("", "end", values=row,
                        tags=("alt" if i % 2 else "norm",))
        tree.tag_configure("alt",  background="#1A3A2A")
        tree.tag_configure("norm", background="#0F2A1A")
        ys = ttk.Scrollbar(container, orient="vertical",   command=tree.yview)
        xs = ttk.Scrollbar(container, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
        ys.pack(side="right",  fill="y")
        xs.pack(side="bottom", fill="x")
        tree.pack(fill="both", expand=True)
 
    # ═══════════════════════════════════════════════════════════════
    # CLEAR
    # ═══════════════════════════════════════════════════════════════
    def _clear_all(self):
        # Equation
        if hasattr(self, 'eq_entry'):
            self.eq_entry.delete(0, tk.END)
        # Range
        for w in (self.range_xl, self.range_xu):
            try: w.delete(0, tk.END)
            except Exception: pass
        # Δx
        if hasattr(self, 'dx_entry'):
            try: self.dx_entry.delete(0, tk.END)
            except Exception: pass
        # Tol / maxiter
        for w in (self.tolerance_entry, self.max_iter_entry):
            try: w.delete(0, tk.END)
            except Exception: pass
        self.tolerance_entry.insert(0, "0.0001")
        self.max_iter_entry.insert(0, "100")
        # Root sections
        self._scout_results = []
        self._clear_root_sections()
        self.detect_info.config(text="")
        # Right panel
        self._rebuild_tables_area()
        for w in self.results_frame.winfo_children():
            w.destroy()
        # Status
        self.result_label.config(text="—")
        self.status_label.config(text="Waiting", bg="#1E3A2F", fg=T["accent"])
        # Graph
        if self._graph:
            self._graph.clear()
 
    def _show_error(self, msg):
        self.status_label.config(text="Error ✕",
                                 bg="#3B1A1A", fg=T["accent_red"])
        self.result_label.config(text="—")
        messagebox.showerror("Error", msg)
 
    # ═══════════════════════════════════════════════════════════════
    # MATRIX UI
    # ═══════════════════════════════════════════════════════════════
    def _build_matrix_ui(self):
        self._clear_content()
        self.content.configure(bg=T["mx_panel"])
        main = tk.Frame(self.content, bg=T["mx_panel"])
        main.pack(fill="both", expand=True, padx=16, pady=12)

        left = tk.Frame(main, bg=T["mx_panel"], bd=1, relief="solid",
                        highlightbackground=T["mx_border"], highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))

        lh = tk.Frame(left, bg=T["mx_panel"])
        lh.pack(fill="x", padx=18, pady=(14, 8))
        tk.Label(lh, text="Matrix Operations", bg=T["mx_panel"],
                 fg="#FFFFFF", font=FONTS["head"]).pack(side="left")
        tk.Frame(left, bg=T["mx_border"], height=1).pack(fill="x")

        ctrl = tk.Frame(left, bg=T["mx_panel"])
        ctrl.pack(fill="x", padx=18, pady=10)
        tk.Label(ctrl, text="Operation", bg=T["mx_panel"],
                 fg=T["text_soft"], font=FONTS["body"]
                 ).grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.matrix_operation = tk.StringVar(value="Addition")
        self.operation_combo  = ttk.Combobox(ctrl,
            textvariable=self.matrix_operation,
            state="readonly", width=18, font=FONTS["body"],
            values=("Addition","Multiplication","Determinant","Inverse",
                    "Transpose","Power","Solve System","Adjoint"))
        self.operation_combo.grid(row=0, column=1, padx=(0, 16))
        self.operation_combo.bind("<<ComboboxSelected>>",
                                   lambda e: self._generate_matrix_inputs())
        tk.Label(ctrl, text="Equation Form", bg=T["mx_panel"],
                 fg=T["text_soft"], font=FONTS["body"]
                 ).grid(row=0, column=2, sticky="w", padx=(0, 8))
        self.matrix_eqn_input = tk.Entry(ctrl, width=14,
            bg=T["mx_input"], fg="#FFFFFF", insertbackground="white",
            relief="flat", bd=0, highlightthickness=1,
            highlightbackground=T["mx_border"], highlightcolor=T["mx_cyan"],
            font=FONTS["mono"])
        self.matrix_eqn_input.insert(0, "N/A")
        self.matrix_eqn_input.config(state="disabled")
        self.matrix_eqn_input.grid(row=0, column=3, padx=(0, 16))
        self.utility_buttons_frame = tk.Frame(ctrl, bg=T["mx_panel"])
        self.utility_buttons_frame.grid(row=0, column=4)
        self.power_frame = tk.Frame(ctrl, bg=T["mx_panel"])
        tk.Label(self.power_frame, text="Power (n):", bg=T["mx_panel"],
                 fg=T["text_soft"], font=FONTS["body"]
                 ).pack(side="left", padx=(0, 6))
        self.power_entry = tk.Entry(self.power_frame, width=5, justify="center",
            bg=T["mx_input"], fg="#FFFFFF", relief="flat",
            highlightthickness=1, highlightbackground=T["mx_border"],
            font=FONTS["mono"])
        self.power_entry.insert(0, "2")
        self.power_entry.pack(side="left")

        ws_wrap = tk.Frame(left, bg=T["mx_panel"])
        ws_wrap.pack(fill="both", expand=True, padx=18, pady=8)
        canvas    = tk.Canvas(ws_wrap, bg=T["mx_panel"], highlightthickness=0)
        scrollbar = tk.Scrollbar(ws_wrap, orient="horizontal",
                                  command=canvas.xview)
        self.grid_workspace = tk.Frame(canvas, bg=T["mx_panel"])
        self.grid_workspace.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.grid_workspace, anchor="nw")
        canvas.configure(xscrollcommand=scrollbar.set)
        canvas.pack(side="top", fill="both", expand=True)
        scrollbar.pack(side="bottom", fill="x")

        act = tk.Frame(left, bg=T["mx_panel"], height=54)
        act.pack_propagate(False)
        act.pack(fill="x", side="bottom", padx=18, pady=14)
        compute_btn = tk.Button(act, text="⚡  Compute Result",
            bg=T["mx_cyan"], fg="#051B33",
            font=("Segoe UI", 11, "bold"), relief="flat",
            cursor="hand2", command=self._on_matrix_compute)
        compute_btn.pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=10)
        self._hover(compute_btn, T["mx_cyan"], "#00BBCC")
        tk.Button(act, text="✕  Clear",
            bg=T["mx_input"], fg=T["accent_red"],
            font=("Segoe UI", 11, "bold"), relief="flat",
            cursor="hand2", command=self._clear_matrix
            ).pack(side="right", fill="x", expand=True, padx=(8, 0), ipady=10)

        right = tk.Frame(main, bg=T["mx_panel"], bd=1, relief="solid",
                         highlightbackground=T["mx_border"], highlightthickness=1)
        right.pack(side="right", fill="both", expand=True, padx=(10, 0))
        rh = tk.Frame(right, bg=T["mx_panel"])
        rh.pack(fill="x", padx=18, pady=(14, 8))
        tk.Label(rh, text="Terminal Output", bg=T["mx_panel"],
                 fg="#FFFFFF", font=FONTS["head"]).pack(side="left")
        tk.Frame(right, bg=T["mx_border"], height=1).pack(fill="x")
        self.matrix_results_box = tk.Text(right,
            bg="#0A0F1E", fg="#4ADE80", insertbackground="white",
            font=("Consolas", 11), relief="flat",
            padx=18, pady=16, bd=0, wrap="none")
        self.matrix_results_box.pack(fill="both", expand=True,
                                      padx=14, pady=(10, 14))
        self.matrix_results_box.insert("1.0",
            "System idle.\nConfigure matrix fields and press Compute.")

        self.root.after(100, self._generate_matrix_inputs)

    def _generate_matrix_inputs(self):
        op = self.matrix_operation.get()
        self.power_frame.grid_remove()
        if op == "Power":
            self.power_frame.grid(row=0, column=4, padx=15, pady=5, sticky="w")
        self.matrix_eqn_input.config(state="normal")
        self.matrix_eqn_input.delete(0, tk.END)
        if op == "Solve System":
            self.matrix_eqn_input.insert(0, "A*X = B")
        else:
            self.matrix_eqn_input.insert(0, "N/A")
            self.matrix_eqn_input.config(state="disabled")
        for btn in self.utility_buttons_frame.winfo_children():
            btn.destroy()
        for frame in self.matrix_frames:
            frame.destroy()
        self.matrices_list = []
        self.matrix_frames = []
        if op in ("Addition", "Multiplication"):
            tk.Button(self.utility_buttons_frame, text="+ Matrix",
                bg=T["mx_blue"], fg="white",
                font=("Segoe UI", 9, "bold"), relief="flat",
                command=self._append_matrix).pack(side="left", padx=5)
            self.remove_btn = tk.Button(self.utility_buttons_frame,
                text="− Remove", bg="#8B2020", fg="white",
                font=("Segoe UI", 9, "bold"), relief="flat",
                command=self._remove_last_matrix)
            self.remove_btn.pack_forget()
            self._add_matrix_card("Matrix A")
            self._add_matrix_card("Matrix B")
        elif op == "Solve System":
            self._add_matrix_card("Matrix A  (Coefficients)")
            self._add_matrix_card("Matrix B  (Constants)", default_cols=1)
        else:
            self._add_matrix_card("Matrix A")

    def _add_matrix_card(self, label_text, default_rows=3,
                          default_cols=3, lock_cols=None):
        frame = tk.LabelFrame(self.grid_workspace, text=f"  {label_text}  ",
            bg=T["mx_card"], fg="#FFFFFF", font=("Segoe UI", 10, "bold"),
            padx=10, pady=10, relief="solid", bd=1,
            highlightbackground=T["mx_border"])
        frame.pack(side="left", fill="both", expand=True, padx=10, pady=5)
        self.matrix_frames.append(frame)
        dim = tk.Frame(frame, bg=T["mx_card"])
        dim.pack(fill="x", pady=(0, 10))
        tk.Label(dim, text="R:", bg=T["mx_card"],
                 fg=T["text_muted"], font=("Segoe UI", 9, "bold")
                 ).pack(side="left", padx=2)
        r_spin = tk.Spinbox(dim, from_=1, to=10, width=3, justify="center",
            wrap=True, buttonbackground=T["mx_panel"],
            bg=T["mx_input"], fg="#FFFFFF")
        r_spin.delete(0, "end"); r_spin.insert(0, str(default_rows))
        r_spin.pack(side="left", padx=5)
        tk.Label(dim, text="C:", bg=T["mx_card"],
                 fg=T["text_muted"], font=("Segoe UI", 9, "bold")
                 ).pack(side="left", padx=2)
        c_spin = tk.Spinbox(dim, from_=1, to=10, width=3, justify="center",
            wrap=True, buttonbackground=T["mx_panel"],
            bg=T["mx_input"], fg="#FFFFFF")
        c_spin.delete(0, "end"); c_spin.insert(0, str(default_cols))
        c_spin.pack(side="left", padx=5)
        if lock_cols is not None:
            c_spin.config(state="disabled")
        holder = tk.Frame(frame, bg=T["mx_card"])
        holder.pack(fill="both", expand=True)
        meta = {"label": label_text, "r_spin": r_spin, "c_spin": c_spin,
                "holder": holder, "entries": []}
        r_spin.config(command=lambda: self._rebuild_matrix_grid(meta))
        c_spin.config(command=lambda: self._rebuild_matrix_grid(meta))
        self.matrices_list.append(meta)
        self._rebuild_matrix_grid(meta)

    def _rebuild_matrix_grid(self, meta):
        try:
            rows = int(meta["r_spin"].get())
            cols = int(meta["c_spin"].get())
        except ValueError:
            return
        for w in meta["holder"].winfo_children():
            w.destroy()
        meta["entries"] = []
        for r in range(rows):
            row_entries = []
            for c in range(cols):
                ent = tk.Entry(meta["holder"], width=5, justify="center",
                    bg=T["mx_input"], fg="#FFFFFF", insertbackground="white",
                    relief="flat", bd=0, highlightthickness=1,
                    highlightbackground=T["mx_border"],
                    highlightcolor=T["mx_cyan"], font=FONTS["mono"])
                ent.grid(row=r, column=c, padx=3, pady=3)
                ent.insert(0, "0")
                row_entries.append(ent)
            meta["entries"].append(row_entries)

    def _append_matrix(self):
        letter = chr(65 + len(self.matrices_list))
        self._add_matrix_card(f"Matrix {letter}")
        if len(self.matrices_list) > 2:
            self.remove_btn.pack(side="left", padx=5)

    def _remove_last_matrix(self):
        if len(self.matrices_list) <= 2:
            return
        self.matrices_list.pop()
        self.matrix_frames.pop().destroy()
        if len(self.matrices_list) == 2:
            self.remove_btn.pack_forget()

    def _read_matrix(self, meta) -> np.ndarray:
        return np.array([[float(cell.get().strip() or "0")
                          for cell in row] for row in meta["entries"]])

    def _on_matrix_compute(self):
        if not self.matrices_list:
            return
        op = self.matrix_operation.get()
        try:
            A   = self._read_matrix(self.matrices_list[0])
            out = f"⚡ {op.upper()} — executing...\n" + "─"*44 + "\n\n"
            B   = (self._read_matrix(self.matrices_list[1])
                   if len(self.matrices_list) >= 2 else None)
            self.matrix_results_box.delete("1.0", tk.END)

            if op == "Addition":
                mats = [self._read_matrix(m) for m in self.matrices_list]
                out += "Result  A + B [+ ...]:\n" + format_matrix(matrix_addition(*mats))
            elif op == "Multiplication":
                mats = [self._read_matrix(m) for m in self.matrices_list]
                out += "Result  A × B:\n" + format_matrix(matrix_multiplication(*mats))
            elif op == "Transpose":
                out += "Aᵀ =\n" + format_matrix(matrix_transpose(A))
            elif op == "Determinant":
                det = matrix_determinant(A)
                out += f"det(A)  =  {int(round(det)) if det == int(det) else round(det,6)}"
            elif op == "Inverse":
                out += "A⁻¹ =\n" + format_matrix(matrix_inverse(A))
            elif op == "Power":
                try:    n = int(self.power_entry.get())
                except: raise ValueError("Power must be an integer.")
                out += f"A^{n} =\n" + format_matrix(matrix_power(A, n))
            elif op == "Adjoint":
                out += "adj(A) =\n" + format_matrix(matrix_adjoint(A))
            elif op == "Solve System":
                res, desc = parse_equation_form(self.matrix_eqn_input.get(), A, B)
                out += f"Path: {desc}\n\nResult X:\n" + format_matrix(res)

            self.matrix_results_box.insert(tk.END, out)
        except Exception as err:
            self.matrix_results_box.delete("1.0", tk.END)
            self.matrix_results_box.insert("1.0", f"❌  Error — {op}\n\n{err}")
            messagebox.showerror("Matrix Error", str(err))

    def _clear_matrix(self):
        self.matrix_results_box.delete("1.0", tk.END)
        self.matrix_results_box.insert("1.0", "Cleared. Ready.")
        for mm in self.matrices_list:
            for row in mm["entries"]:
                for cell in row:
                    cell.delete(0, tk.END)
                    cell.insert(0, "0")

    # ═══════════════════════════════════════════════════════════════
    # SHARED WIDGET HELPERS
    # ═══════════════════════════════════════════════════════════════
    def _lbl(self, parent, text, **pack_kw):
        tk.Label(parent, text=text, bg=T["bg_panel"],
                 fg=T["text_soft"], font=FONTS["body"]).pack(
            anchor="w", **pack_kw)

    def _entry(self, parent, mono=False, width=20):
        font = FONTS["mono_s"] if mono else FONTS["body"]
        e = tk.Entry(parent, bg=T["bg_input"], fg=T["text"],
                     insertbackground=T["text"],
                     relief="flat", font=font, width=width,
                     highlightbackground=T["border"],
                     highlightcolor=T["accent"],
                     highlightthickness=1)
        return e

    def _hover(self, widget, normal_bg, hover_bg):
        widget.bind("<Enter>", lambda e: widget.config(bg=hover_bg))
        widget.bind("<Leave>", lambda e: widget.config(bg=normal_bg))
 

if __name__ == "__main__":
    root = tk.Tk()
    app  = NumericalMethodsGUI(root)
    root.mainloop()