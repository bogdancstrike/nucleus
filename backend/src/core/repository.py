"""Old path of `src.core.data.repository`, kept only for files another change still holds.

An alias, not a copy: `import src.core.repository` returns the very module, so state and
monkeypatches are shared. Delete once nothing imports `src.core.repository`.
"""

import sys
from importlib import import_module

sys.modules[__name__] = import_module("src.core.data.repository")
