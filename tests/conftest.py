"""Fail the run when xdist loses part of it."""

import pytest

_BROKEN = []


def pytest_internalerror(excrepr):
    _BROKEN.append(excrepr)


@pytest.hookimpl(optionalhook=True)
def pytest_testnodedown(error):
    if error:
        _BROKEN.append(error)


def pytest_sessionfinish(session):
    # xdist can lose a failed test here and still exit 0.
    if _BROKEN and not session.exitstatus:
        session.exitstatus = pytest.ExitCode.INTERNAL_ERROR
