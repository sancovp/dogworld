"""A world lives only where there is a lock for it. Where there is none, what needs one is skipped and said to be."""
import shutil
import sys

import pytest

NEEDS_A_LOCK = ("test_box.py", "test_spawning.py")
NEEDS_NONE = ("without_a_lock", "door_that_would", "website_s_door", "through_a_link", "seed", "name_is_one_word")


def pytest_collection_modifyitems(items):
    if sys.platform == "darwin" and shutil.which("sandbox-exec", path="/usr/bin"):
        return
    for item in items:
        if item.path.name in NEEDS_A_LOCK and not any(word in item.name for word in NEEDS_NONE):
            item.add_marker(pytest.mark.skip(reason="this system has no lock for a world yet: worlds run on macOS"))
