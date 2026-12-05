"""Old path of `src.core.utils.clock`, kept only for files another change still holds.

An alias, not a copy: `import src.core.clock` returns the very module, so state and
monkeypatches are shared. Delete once nothing imports `src.core.clock`.
"""

import sys
from importlib import import_module

sys.modules[__name__] = import_module("src.core.utils.clock")
