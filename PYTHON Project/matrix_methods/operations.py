import numpy as np

def matrix_addition(*matrices: np.ndarray) -> np.ndarray:
    if len(matrices) < 2:
        raise ValueError("Need at least two matrices for addition.")
    result = matrices[0].astype(float)
    for m in matrices[1:]:
        if m.shape != result.shape:
            raise ValueError(
                f"Shape mismatch for addition: {result.shape} vs {m.shape}.")
        result = result + m.astype(float)
    return result


def matrix_multiplication(*matrices: np.ndarray) -> np.ndarray:
    if len(matrices) < 2:
        raise ValueError("Need at least two matrices for multiplication.")
    result = matrices[0].astype(float)
    for m in matrices[1:]:
        if result.shape[1] != m.shape[0]:
            raise ValueError(
                f"Cannot multiply: cols={result.shape[1]}, rows={m.shape[0]}.")
        result = result @ m.astype(float)
    return result


def matrix_transpose(A: np.ndarray) -> np.ndarray:
    return A.T.astype(float)


def matrix_determinant(A: np.ndarray) -> float:
    _assert_square(A, "Determinant")
    return float(np.linalg.det(A.astype(float)))


def matrix_inverse(A: np.ndarray) -> np.ndarray:
    _assert_square(A, "Inverse")
    det = np.linalg.det(A.astype(float))
    if abs(det) < 1e-12:
        raise ValueError("Matrix is singular (det ≈ 0); inverse does not exist.")
    return np.linalg.inv(A.astype(float))


def matrix_power(A: np.ndarray, n: int) -> np.ndarray:
    _assert_square(A, "Power")
    return np.linalg.matrix_power(A.astype(float), n)


def matrix_adjoint(A: np.ndarray) -> np.ndarray:
    _assert_square(A, "Adjoint")
    A  = A.astype(float)
    n  = A.shape[0]
    adj = np.zeros_like(A)
    for i in range(n):
        for j in range(n):
            minor = np.delete(np.delete(A, i, axis=0), j, axis=1)
            adj[j, i] = ((-1) ** (i + j)) * np.linalg.det(minor)
    return adj


def solve_linear_system(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    _assert_square(A, "Solve System (A)")
    det = np.linalg.det(A.astype(float))
    if abs(det) < 1e-12:
        raise ValueError("Matrix A is singular; the system has no unique solution.")
    return np.linalg.solve(A.astype(float), B.astype(float))


def format_matrix(arr: np.ndarray) -> str:
    """Return a pretty-printed string representation."""
    arr = np.asarray(arr, dtype=float)
    if arr.ndim == 0:
        val = arr.item()
        return f"{int(val)}" if val == int(val) else f"{val:.4f}"
    if arr.ndim == 1:
        arr = arr.reshape(-1, 1)
    lines = []
    for row in arr:
        parts = []
        for v in row:
            parts.append(f"{int(v):>8}" if v == int(v) else f"{v:>8.4f}")
        lines.append("  ".join(parts))
    return "[\n" + "\n".join(lines) + "\n]"


def parse_equation_form(eqn_str: str, A: np.ndarray, B: np.ndarray):
    """
    Evaluate a matrix equation string and return (result, description).
    Supported: A*X=B | AX=B | A+B | A-B | A*B | AB
    """
    cleaned = eqn_str.replace(" ", "").upper()
    if cleaned in ("A*X=B", "AX=B", "X=A^-1*B", "X=INV(A)*B"):
        return solve_linear_system(A, B), "X = A⁻¹ · B"
    if cleaned in ("A+B", "X=A+B"):
        return matrix_addition(A, B), "A + B"
    if cleaned in ("A-B", "X=A-B"):
        return (A - B).astype(float), "A − B"
    if cleaned in ("A*B", "AB", "X=A*B"):
        return matrix_multiplication(A, B), "A × B"
    raise ValueError(
        f"Unrecognised equation form: '{eqn_str}'\n"
        "Supported:  A*X=B  |  A+B  |  A-B  |  A*B"
    )


def _assert_square(A: np.ndarray, op: str):
    r, c = A.shape
    if r != c:
        raise ValueError(f"{op} requires a square matrix. Got {r}×{c}.")