"""Share one parse of each large SAT screen between the processes of a test run."""

import os
import shutil
import tempfile
from pathlib import Path

from apcy import yamlio

_DIRECTORY = "APCY_TEST_SCREEN_CACHE"


def pytest_configure(config):
    # xdist workers have workerinput and inherit the directory their controller made.
    if not hasattr(config, "workerinput"):
        directory = tempfile.mkdtemp(prefix="apcy-screen-")
        os.environ[_DIRECTORY] = directory
        config.add_cleanup(lambda: shutil.rmtree(directory, ignore_errors=True))
    yamlio.screen_cache = Path(os.environ[_DIRECTORY])
