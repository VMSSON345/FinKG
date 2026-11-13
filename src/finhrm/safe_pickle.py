"""Load BetaE-format pickles (external downloads included) without executing arbitrary code.

Only plain containers are allowed; any other global in the pickle raises UnpicklingError.
"""

from __future__ import annotations

import pickle
from pathlib import Path

_ALLOWED = {
    ("builtins", "set"), ("builtins", "frozenset"), ("builtins", "dict"), ("builtins", "list"),
    ("builtins", "tuple"), ("builtins", "int"), ("builtins", "str"), ("builtins", "float"),
    ("collections", "defaultdict"), ("collections", "OrderedDict"),
}


class _Restricted(pickle.Unpickler):
    def find_class(self, module: str, name: str):
        if (module, name) in _ALLOWED:
            return super().find_class(module, name)
        raise pickle.UnpicklingError(f"global {module}.{name} not allowed")


def load(path: str | Path):
    with open(path, "rb") as f:
        return _Restricted(f).load()
