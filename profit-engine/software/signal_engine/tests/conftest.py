import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
FIX = Path(__file__).parent / "fixtures"


def load(name):
    return json.loads((FIX / name).read_text())


@pytest.fixture
def con(tmp_path):
    from signalengine.db import connect
    return connect(tmp_path / "t.db")


@pytest.fixture
def sources():
    return json.loads((ROOT / "config" / "sources.json").read_text())


@pytest.fixture
def scoring():
    return json.loads((ROOT / "config" / "scoring.json").read_text())


def src(sources, sid):
    return next(s for s in sources["sources"] if s["id"] == sid)
