"""Evaluate an expression exactly with SageMath."""

from sage.all import sage_eval


def evaluate(inputs: dict[str, object]) -> dict[str, object]:
    """Return an expression's exact value and its decimal value.

    Args:
        inputs: `expression`, in Sage, with k, n and x as variables.

    Returns:
        The decimal value, and the exact one as Sage prints it.
    """
    exact = sage_eval(str(inputs['expression']), cmds="k, n, x = var('k n x')")
    return {'status': 'reported', 'value': float(exact.n()), 'exact': str(exact)}
