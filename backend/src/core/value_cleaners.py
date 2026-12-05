"""Old path of `src.core.utils.value_cleaners`, kept only for files another change still holds.

An alias, not a copy: `import src.core.value_cleaners` returns the very module, so state and
monkeypatches are shared. Delete once nothing imports `src.core.value_cleaners`.
"""

import sys
from importlib import import_module

sys.modules[__name__] = import_module("src.core.utils.value_cleaners")
