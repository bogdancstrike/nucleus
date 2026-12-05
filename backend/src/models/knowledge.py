"""Old path of `src.models.content.knowledge`, kept only for files another change still holds.

An alias, not a copy: importing it returns the very module, so state and monkeypatches
are shared. Delete once nothing imports `src.models.knowledge`.
"""

import sys
from importlib import import_module

sys.modules[__name__] = import_module("src.models.content.knowledge")
