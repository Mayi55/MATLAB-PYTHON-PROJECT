import numpy as np
from typing import Callable

Func = Callable[[float], float]

# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _safe_f(func: Func, x: float):
    try:
        y = float(func(x))
        return y if np.isfinite(y) else None
    except Exception:
        return None


def _is_new_root(r: float, seen: list, tol: float) -> bool:
    return all(abs(r - s) > tol for s in seen)


# ─────────────────────────────────────────────────────────────────────────────
# BRACKET SCANNER
# ─────────────────────────────────────────────────────────────────────────────
def scan_brackets(func: Func, xl: float, xu: float,
                  scan_points: int = 2000) -> list:
    xs             = np.linspace(xl, xu, scan_points)
    brackets       = []
    prev_x, prev_y = None, None
    for x in xs:
        y = _safe_f(func, float(x))
        if y is None:
            prev_x, prev_y = None, None
            continue
        if prev_y is not None:
            # Sign change — root is bracketed
            if prev_y * y < 0:
                brackets.append((float(prev_x), float(x)))
            # Near-zero touch — treat as root location
            elif abs(y) < 1e-8:
                half = (xu - xl) / scan_points
                brackets.append((float(x) - half, float(x) + half))
        prev_x, prev_y = float(x), y
    return brackets

# ─────────────────────────────────────────────────────────────────────────────
# ROOT SCOUT  — public API used by the GUI for all non-Incremental methods
# ─────────────────────────────────────────────────────────────────────────────

def scout_roots(func: Func, xl: float, xu: float,
                method: str = "Bisection",
                margin_factor: float = 0.3) -> list:
    """
    Scan [xl, xu] with incremental-style detection and return one dict
    per detected root containing:
        estimated_root : float
        bracket        : (a, b)   tight sign-change bracket
        suggested      : dict     method-specific pre-filled inputs

    suggested keys:
        Bisection / False Position  →  {'xl': float, 'xu': float}
        Newton-Raphson              →  {'xi': float}
        Secant                      →  {'x_prev': float, 'x_curr': float}
    """
    brackets = scan_brackets(func, xl, xu, scan_points=4000)
    results  = []
    span_total = abs(xu - xl)

    for a, b in brackets:
        mid = (a + b) / 2.0

        # Refine estimate — bisect toward tighter sign-change side
        fa   = _safe_f(func, a)
        fmid = _safe_f(func, mid)
        if fa is not None and fmid is not None:
            est = (a + mid) / 2.0 if fa * fmid < 0 else (mid + b) / 2.0
        else:
            est = mid

        span   = abs(b - a)
        margin = max(span * margin_factor, span_total * 0.05)
        sug_xl = round(a - margin, 4)
        sug_xu = round(b + margin, 4)

        if method in ("Bisection", "False Position"):
            suggested = {'xl': sug_xl, 'xu': sug_xu}
        elif method == "Newton-Raphson":
            suggested = {'xi': round(est, 4)}
        elif method == "Secant":
            suggested = {'x_prev': sug_xl, 'x_curr': sug_xu}
        else:
            suggested = {'xl': sug_xl, 'xu': sug_xu}

        results.append({
            'estimated_root': round(est, 4),
            'bracket':        (a, b),
            'suggested':      suggested,
        })

    return results


# ─────────────────────────────────────────────────────────────────────────────
# 1. INCREMENTAL SEARCH
# ─────────────────────────────────────────────────────────────────────────────

def incremental_search(func: Func, xl: float, dx: float,
                       tolerance: float = 1e-4,
                       max_iter: int = 100) -> dict:
    orig_dx  = abs(float(dx))
    table    = []
    roots_found: list[tuple[float, int]] = []
    seen_roots: list[float] = []
    x        = float(xl)
    scan_end = float(xl) + orig_dx * max_iter

    fxl0 = _safe_f(func, x)
    fxu0 = _safe_f(func, x + orig_dx)
    table.append([
        "Initial Input",
        round(x, 6), round(orig_dx, 8), round(x + orig_dx, 6),
        round(fxl0, 8) if fxl0 is not None else "N/A",
        round(fxu0, 8) if fxu0 is not None else "N/A",
        "N/A", "User input — scan start"
    ])

    def _refine(a: float, b: float):
        rows, la, rb, mid, iters = [], a, b, a, 0
        for sub in range(1, 201):
            iters += 1
            mid   = (la + rb) / 2.0
            fla   = _safe_f(func, la)
            fmid  = _safe_f(func, mid)
            if fla is None or fmid is None:
                break
            prod = fla * fmid
            rows.append([
                f"  refine {sub}",
                round(la, 8), round(mid - la, 10), round(mid, 8),
                round(fla, 8), round(fmid, 8), round(prod, 8),
                f"Bisect [{round(a,4)}, {round(b,4)}]"
            ])
            if abs(fmid) < tolerance or (rb - la) < tolerance * 0.1:
                break
            if prod < 0:
                rb = mid
            else:
                la = mid
        return round(mid, 8), iters, rows

    iteration = 0
    while iteration < max_iter and x <= scan_end:
        iteration += 1
        xu_step = x + orig_dx
        fxl = _safe_f(func, x)
        fxu = _safe_f(func, xu_step)

        if fxl is None or fxu is None:
            x = xu_step
            continue

        product = fxl * fxu

        if product == 0.0:
            r = xu_step if abs(fxu) <= abs(fxl) else x
            table.append([
                iteration, round(x, 6), round(orig_dx, 8),
                round(xu_step, 6), round(fxl, 8), round(fxu, 8),
                0.0, f"Exact root at {round(r, 8)}"
            ])
            if _is_new_root(r, seen_roots, tolerance):
                seen_roots.append(r)
                roots_found.append((round(r, 8), iteration))
            x = xu_step
            if not scan_brackets(func, x, scan_end):
                break
            continue

        if product > 0:
            table.append([
                iteration, round(x, 6), round(orig_dx, 8),
                round(xu_step, 6), round(fxl, 8), round(fxu, 8),
                round(product, 8), "No sign change — continue"
            ])
            x = xu_step
            continue

        table.append([
            iteration, round(x, 6), round(orig_dx, 8),
            round(xu_step, 6), round(fxl, 8), round(fxu, 8),
            round(product, 8), "Sign change — refining..."
        ])
        root_val, refine_iters, refine_rows = _refine(x, xu_step)
        table.extend(refine_rows)

        if _is_new_root(root_val, seen_roots, tolerance):
            seen_roots.append(root_val)
            roots_found.append((root_val, refine_iters))

        x = xu_step
        if not scan_brackets(func, x, scan_end):
            break

    root_val = roots_found[0][0] if roots_found else round(x, 6)
    return {
        'columns':     ['Iteration', 'xl', 'Dx', 'xu',
                        'f(xl)', 'f(xu)', 'f(xl)*f(xu)', 'Remarks'],
        'table':       table,
        'roots_found': roots_found,
        'root':        root_val,
        'converged':   len(roots_found) > 0,
    }


# ─────────────────────────────────────────────────────────────────────────────
# 2. BISECTION
# ─────────────────────────────────────────────────────────────────────────────

def bisection_method(func: Func, xl: float, xu: float,
                     tolerance: float = 1e-4,
                     max_iter: int = 100,
                     user_xl: float = None,
                     user_xu: float = None) -> dict:
    fxl_init = _safe_f(func, xl)
    fxu_init = _safe_f(func, xu)
    if fxl_init is None or fxu_init is None:
        raise ValueError("Function undefined at one or both bracket endpoints.")
    if fxl_init * fxu_init >= 0:
        raise ValueError(
            f"f(xl)={fxl_init:.6f} and f(xu)={fxu_init:.6f} must have opposite signs.")

    xl_w, xu_w = float(xl), float(xu)
    table      = []
    old_xr     = None
    xr         = xl_w
    converged  = False
    found_iter = None

    display_xl = user_xl if user_xl is not None else xl
    display_xu = user_xu if user_xu is not None else xu
    fxl_d = _safe_f(func, display_xl)
    fxu_d = _safe_f(func, display_xu)
    table.append([
        "Initial Input",
        round(display_xl, 6), "—", round(display_xu, 6),
        round(fxl_d, 8) if fxl_d is not None else "N/A",
        round(fxu_d, 8) if fxu_d is not None else "N/A",
        "N/A", "N/A", "User input interval"
    ])

    for iteration in range(1, max_iter + 1):
        xr  = (xl_w + xu_w) / 2.0
        fxl = _safe_f(func, xl_w)
        fxr = _safe_f(func, xr)
        if fxl is None or fxr is None:
            break
        product = fxl * fxr

        if old_xr is not None and xr != 0:
            ea     = abs((xr - old_xr) / xr) * 100
            ea_str = f"{ea:.6f}%"
        else:
            ea, ea_str = None, "N/A"

        remark = ("Root in left half → xu=xr" if product < 0
                  else "Root in right half → xl=xr" if product > 0
                  else "Exact root found")

        table.append([
            iteration,
            round(xl_w, 6), round(xr, 6), round(xu_w, 6),
            round(fxl, 8), round(fxr, 8),
            round(product, 8), ea_str, remark
        ])

        converged = (
            iteration >= 2 and (
                product == 0.0 or abs(fxr) < tolerance or
                (ea is not None and ea < tolerance * 100)
            )
        )
        if converged:
            found_iter = iteration
            break
        if product < 0:
            xu_w = xr
        elif product > 0:
            xl_w = xr
        old_xr = xr

    return {
        'columns':    ['Iter', 'xl', 'xr', 'xu',
                       'f(xl)', 'f(xr)', 'f(xl)*f(xr)', 'Ea%', 'Remarks'],
        'table':      table,
        'root':       round(xr, 6),
        'converged':  converged,
        'found_iter': found_iter or max(1, len(table) - 1),
    }


# ─────────────────────────────────────────────────────────────────────────────
# 3. FALSE POSITION
# ─────────────────────────────────────────────────────────────────────────────

def false_position_method(func: Func, xl: float, xu: float,
                           tolerance: float = 1e-4,
                           max_iter: int = 100,
                           user_xl: float = None,
                           user_xu: float = None) -> dict:
    fxl_init = _safe_f(func, xl)
    fxu_init = _safe_f(func, xu)
    if fxl_init is None or fxu_init is None:
        raise ValueError("Function undefined at one or both bracket endpoints.")
    if fxl_init * fxu_init >= 0:
        raise ValueError(
            f"f(xL)={fxl_init:.6f} and f(xU)={fxu_init:.6f} must have opposite signs.")

    xl_w, xu_w = float(xl), float(xu)
    table      = []
    old_xr     = None
    xr         = xl_w
    converged  = False
    found_iter = None

    display_xl = user_xl if user_xl is not None else xl
    display_xu = user_xu if user_xu is not None else xu
    fxl_d = _safe_f(func, display_xl)
    fxu_d = _safe_f(func, display_xu)
    table.append([
        "Initial Input",
        round(display_xl, 6), round(display_xu, 6), "—",
        round(fxl_d, 8) if fxl_d is not None else "N/A",
        round(fxu_d, 8) if fxu_d is not None else "N/A",
        "—", "N/A", "N/A", "User input interval"
    ])

    for iteration in range(1, max_iter + 1):
        fxl = _safe_f(func, xl_w)
        fxu = _safe_f(func, xu_w)
        if fxl is None or fxu is None:
            break
        denom = fxl - fxu
        if denom == 0:
            break
        xr  = (xu_w * fxl - xl_w * fxu) / denom
        fxr = _safe_f(func, xr)
        if fxr is None:
            break
        product = fxl * fxr

        if old_xr is not None and xr != 0:
            ea     = abs((xr - old_xr) / xr) * 100
            ea_str = f"{ea:.6f}%"
        else:
            ea, ea_str = None, "N/A"

        remark = ("Root in left → xU=xR" if product < 0
                  else "Root in right → xL=xR" if product > 0
                  else "Exact root → STOP")

        table.append([
            iteration,
            round(xl_w, 6), round(xu_w, 6), round(xr, 6),
            round(fxl, 8), round(fxu, 8), round(fxr, 8),
            ea_str, round(product, 8), remark
        ])

        converged = (
            iteration >= 2 and (
                product == 0.0 or abs(fxr) < tolerance or
                (ea is not None and ea < tolerance * 100)
            )
        )
        if converged:
            found_iter = iteration
            break
        if product < 0:
            xu_w = xr
        else:
            xl_w = xr
        old_xr = xr

    return {
        'columns':    ['Iter', 'xL', 'xU', 'xR',
                       'f(xL)', 'f(xU)', 'f(xR)', 'Ea%', 'f(xL)*f(xR)', 'Remarks'],
        'table':      table,
        'root':       round(xr, 6),
        'converged':  converged,
        'found_iter': found_iter or max(1, len(table) - 1),
    }


# ─────────────────────────────────────────────────────────────────────────────
# 4. NEWTON-RAPHSON  (single-start; GUI calls once per detected root)
# ─────────────────────────────────────────────────────────────────────────────

def newton_raphson_method(func: Func, derivative: Func, xi: float,
                           tolerance: float = 1e-4,
                           max_iter: int = 100) -> dict:
    table      = []
    old_x      = None
    converged  = False
    found_iter = None
    x          = float(xi)

    fxi0  = _safe_f(func, x)
    fpxi0 = _safe_f(derivative, x)
    table.append([
        "Initial Input", round(x, 8),
        round(fxi0, 8)  if fxi0  is not None else "N/A",
        round(fpxi0, 8) if fpxi0 is not None else "N/A",
        "—", "N/A", "User input xi"
    ])

    for iteration in range(1, max_iter + 1):
        fxi  = _safe_f(func, x)
        fpxi = _safe_f(derivative, x)

        if fxi is None or fpxi is None:
            table.append([iteration, round(x, 8), "N/A", "N/A",
                          "N/A", "N/A", "Undefined → stop"])
            break
        if fpxi == 0.0:
            table.append([iteration, round(x, 8), round(fxi, 8),
                          0.0, "N/A", "N/A", "f'(x)=0 → fails"])
            break

        x_next = x - (fxi / fpxi)
        if old_x is not None and x_next != 0:
            ea     = abs((x_next - x) / x_next) * 100
            ea_str = f"{ea:.6f}%"
        else:
            ea, ea_str = None, "N/A"

        remark = ("Near-exact root" if abs(fxi) < tolerance
                  else "Converged" if ea is not None and ea < tolerance * 100
                  else "Iterating...")

        table.append([
            iteration,
            round(x, 8), round(fxi, 8), round(fpxi, 8),
            round(x_next, 8), ea_str, remark
        ])

        converged = (
            iteration >= 2 and (
                abs(fxi) < tolerance or
                (ea is not None and ea < tolerance * 100)
            )
        )
        old_x = x
        x     = x_next
        if converged:
            found_iter = iteration
            break

    return {
        'columns':    ['Iter', 'xi', 'f(xi)', "f'(xi)", 'xi+1', 'Ea%', 'Remarks'],
        'table':      table,
        'root':       round(x, 6),
        'converged':  converged,
        'found_iter': found_iter or max(1, len(table) - 1),
    }


# ─────────────────────────────────────────────────────────────────────────────
# 5. SECANT
# ─────────────────────────────────────────────────────────────────────────────

def secant_method(func: Func, x_prev: float, x_curr: float,
                   tolerance: float = 1e-4,
                   max_iter: int = 100,
                   user_xl: float = None,
                   user_xu: float = None) -> dict:
    xp = float(x_prev)
    xc = float(x_curr)

    display_xp = user_xl if user_xl is not None else xp
    display_xc = user_xu if user_xu is not None else xc
    fxp_d = _safe_f(func, display_xp)
    fxc_d = _safe_f(func, display_xc)

    table      = []
    converged  = False
    found_iter = None

    table.append([
        "Initial Input",
        round(display_xp, 8), round(display_xc, 8), "—",
        round(fxp_d, 8) if fxp_d is not None else "N/A",
        round(fxc_d, 8) if fxc_d is not None else "N/A",
        "—", "N/A", "User input x(i-1) and xi"
    ])

    for iteration in range(1, max_iter + 1):
        f_prev = _safe_f(func, xp)
        f_curr = _safe_f(func, xc)

        if f_prev is None or f_curr is None:
            table.append([iteration, round(xp, 8), round(xc, 8), "N/A",
                          "N/A", "N/A", "N/A", "N/A", "Undefined → stop"])
            break
        denom = f_curr - f_prev
        if denom == 0:
            table.append([iteration, round(xp, 8), round(xc, 8), "N/A",
                          round(f_prev, 8), round(f_curr, 8), "N/A",
                          "N/A", "Division by zero → stop"])
            break

        x_next = xc - (f_curr * (xc - xp)) / denom
        f_next = _safe_f(func, x_next)
        if f_next is None:
            break

        ea     = abs((x_next - xc) / x_next) * 100 if x_next != 0 else 0.0
        ea_str = f"{ea:.6f}%" if iteration > 1 else "N/A"

        remark = ("Root found" if abs(f_next) < tolerance
                  else "Converged" if iteration > 1 and ea < tolerance * 100
                  else "Iterating...")

        table.append([
            iteration,
            round(xp, 8), round(xc, 8), round(x_next, 8),
            round(f_prev, 8), round(f_curr, 8), round(f_next, 8),
            ea_str, remark
        ])

        converged = (
            iteration >= 2 and (
                abs(f_next) < tolerance or
                (x_next != 0 and ea < tolerance * 100)
            )
        )
        xp = xc
        xc = x_next
        if converged:
            found_iter = iteration
            break

    return {
        'columns':    ['Iter', 'x(i-1)', 'xi', 'x(i+1)',
                       'f(x(i-1))', 'f(xi)', 'f(x(i+1))', 'Ea%', 'Remarks'],
        'table':      table,
        'root':       round(xc, 6),
        'converged':  converged,
        'found_iter': found_iter or max(1, len(table) - 1),
    }