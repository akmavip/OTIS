"""No network or real WinINet settings used here."""
import sys

import pytest

from otis_culling.models import local_inference as local


@pytest.mark.skipif(sys.platform != "win32", reason="Windows socket exclusivity")
def test_once_and_failure(monkeypatch):
    monkeypatch.setattr(local, "_endpoint", None)

    def fail(address):
        raise OSError("unavailable")

    monkeypatch.setattr(local, "_wininet_process_proxy", fail)
    with pytest.raises(OSError):
        local.restrict_metrics()
    assert local._endpoint is None
    addresses = []
    monkeypatch.setattr(local, "_wininet_process_proxy", addresses.append)
    local.restrict_metrics()
    try:
        local.restrict_metrics()
        host, port = local._endpoint.getsockname()
        assert host == "127.0.0.1" and addresses == [f"{host}:{port}"]
        assert not local._endpoint.getsockopt(local.socket.SOL_SOCKET, local.socket.SO_ACCEPTCONN)
    finally:
        local._endpoint.close()


def test_null_handle_never_changes_global_options(monkeypatch):
    import ctypes

    class API:
        def InternetOpenW(*args):
            return None

        def InternetSetOptionW(*args):
            pytest.fail("null handle")

        def InternetCloseHandle(*args):
            pytest.fail("invalid handle")

    monkeypatch.setattr(ctypes, "WinDLL", lambda *a, **kw: API, raising=False)
    monkeypatch.setattr(ctypes, "get_last_error", lambda: 1, raising=False)
    monkeypatch.setattr(ctypes, "WinError", OSError, raising=False)
    with pytest.raises(OSError):
        local._wininet_process_proxy("127.0.0.1:1")
