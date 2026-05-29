import sympy as sp
import numpy as np
import re


# ── Pre-processing map ───────────────────────────────────────────────────────
_REPLACEMENTS = [
    (r'\^',        '**'),          # x^2 → x**2
    (r'(?<![a-z])e(?![a-z])', 'E'),  # bare 'e' → SymPy E (Euler's number)
    (r'\bln\b',    'log'),         # ln → log
    (r'\barcsin\b','asin'),
    (r'\barccos\b','acos'),
    (r'\barctan\b','atan'),
    (r'\bsqrt\b',  'sqrt'),
]


def _preprocess(expr_str: str) -> str:
    """Normalize user input string before SymPy parsing."""
    s = expr_str.strip()
    for pat, repl in _REPLACEMENTS:
        s = re.sub(pat, repl, s)
    return s


def parse_function(expr_str: str):
    """
    Parse a mathematical expression string.

    Returns
    -------
    func : callable  – evaluates f(x) for a numeric x
    derivative : callable – evaluates f'(x) for a numeric x

    Raises
    ------
    ValueError if the expression cannot be parsed or evaluated.
    """
    cleaned = _preprocess(expr_str)
    x = sp.Symbol('x')

    # SymPy allowed names (math functions accessible by name)
    _ns = {name: getattr(sp, name) for name in dir(sp) if not name.startswith('_')}
    _ns['x'] = x

    try:
        sym_expr = sp.sympify(cleaned, locals=_ns)
    except (sp.SympifyError, SyntaxError, TypeError) as exc:
        raise ValueError(f"Cannot parse expression '{expr_str}': {exc}") from exc

    # Check the expression actually contains x (warn but continue)
    sym_diff = sp.diff(sym_expr, x)

    # Lambdify: use numpy for numeric evaluation
    _modules = [{'ImmutableMatrix': np.array,
                 'Heaviside': lambda t: np.heaviside(t, 0.5)}, 'numpy']
    try:
        func       = sp.lambdify(x, sym_expr, modules=_modules)
        derivative = sp.lambdify(x, sym_diff,  modules=_modules)
    except Exception as exc:
        raise ValueError(f"Cannot compile expression '{expr_str}': {exc}") from exc

    # Wrap to give cleaner error messages at runtime
    def _safe_func(val):
        try:
            result = float(func(val))
            if not np.isfinite(result):
                raise ValueError(f"f({val}) is not finite (got {result}).")
            return result
        except (ZeroDivisionError, FloatingPointError, OverflowError, ValueError):
            raise
        except Exception as exc:
            raise ValueError(f"Error evaluating f({val}): {exc}") from exc

    def _safe_deriv(val):
        try:
            result = float(derivative(val))
            if not np.isfinite(result):
                raise ValueError(f"f'({val}) is not finite (got {result}).")
            return result
        except Exception as exc:
            raise ValueError(f"Error evaluating f'({val}): {exc}") from exc

    return _safe_func, _safe_deriv


def validate_expression(expr_str: str) -> tuple[bool, str]:
    """
    Quick validation check.
    Returns (True, '') on success or (False, error_message).
    """
    try:
        parse_function(expr_str)
        return True, ''
    except ValueError as exc:
        return False, str(exc)