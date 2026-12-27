"""For the tests of scripts/: puts that folder on the path, and loads the scripts whose names are no Python names (they have hyphens)."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
from types import ModuleType

SCRIPTS = Path(__file__).resolve().parents[2] / 'scripts'
sys.path.insert(0, str(SCRIPTS))


def load(name: str) -> ModuleType:
    """scripts/<name>.py as a module, once."""
    key = name.replace('-', '_')
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, SCRIPTS / f'{name}.py')
        module = importlib.util.module_from_spec(spec)
        sys.modules[key] = module
        spec.loader.exec_module(module)
    return sys.modules[key]
