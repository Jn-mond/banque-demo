"""Les scénarios appellent les programmes par les mêmes pilotes que les tests Python."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests/python"))
