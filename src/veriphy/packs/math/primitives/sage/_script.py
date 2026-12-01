"""Run the Sage session as `veriphy-sage`: in this Python when it has Sage, or else in a SageMath distribution's."""

import importlib.util
import os
import shutil
import sys
from collections.abc import Sequence

from veriphy.packs.math.primitives.sage._session import main

SESSION_MODULE = 'veriphy.packs.math.primitives.sage'


def run_script(argv: Sequence[str] | None = None) -> None:
    """Run the Sage session in this Python when it imports Sage, else hand over to `sage -python -m …` on PATH.

    `veriphy-sage` is installed wherever Veriphy is: with passagemath, its Python has Sage. Installed in a virtual
    environment without Sage, it can still reach a SageMath distribution that has Veriphy, so the Lean bridge finds a
    session either way.

    Args:
        argv: The arguments, `sys.argv[1:]` when `None`.
    """
    arguments = list(sys.argv[1:] if argv is None else argv)
    sage = shutil.which('sage')
    if importlib.util.find_spec('sage') is None and sage is not None:
        os.execv(sage, [sage, '-python', '-m', SESSION_MODULE, *arguments])  # noqa: S606  # nosec B606
    main(arguments)
