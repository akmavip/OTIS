"""Keep MediaPipe's WinINet metrics uploader local to this Windows process."""
import socket
import sys
from threading import Lock, Thread

_lock = Lock()
_endpoint = None


def _wininet_process_proxy(endpoint):
    import ctypes as ct
    from ctypes import wintypes as wt

    class Value(ct.Union):
        _fields_ = [("number", wt.DWORD), ("text", wt.LPWSTR), ("time", wt.FILETIME)]

    class Option(ct.Structure):
        _fields_ = [("key", wt.DWORD), ("value", Value)]

    class Options(ct.Structure):
        _fields_ = [("size", wt.DWORD), ("connection", wt.LPWSTR), ("count", wt.DWORD),
                    ("error", wt.DWORD), ("items", ct.POINTER(Option))]

    api = ct.WinDLL("wininet", use_last_error=True)
    api.InternetOpenW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD]
    api.InternetOpenW.restype = wt.HANDLE
    api.InternetSetOptionW.argtypes = [wt.HANDLE, wt.DWORD, wt.LPVOID, wt.DWORD]
    api.InternetCloseHandle.argtypes = [wt.HANDLE]
    # INTERNET_OPEN_TYPE_DIRECT. NEVER pass a null handle to option 75:
    # that would change the machine's settings instead of this process.
    handle = api.InternetOpenW("OTIS local analysis", 1, None, None, 0)
    if not handle:
        raise ct.WinError(ct.get_last_error())
    try:
        # FLAGS = PROXY_TYPE_PROXY, PROXY_SERVER, PROXY_BYPASS.
        items = (Option * 3)(Option(1, Value(number=2)), Option(2, Value(text=endpoint)),
                             Option(3, Value(text="")))
        config = Options(ct.sizeof(Options), None, len(items), 0, items)
        if not api.InternetSetOptionW(handle, 75, ct.byref(config), ct.sizeof(config)):
            raise ct.WinError(ct.get_last_error())
    finally:
        api.InternetCloseHandle(handle)


def _deny_requests(endpoint):
    """Give WinINet a terminal response without a tunnel, logging or forwarding."""
    response = b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"
    while True:
        try:
            peer, _ = endpoint.accept()
        except ConnectionAbortedError:
            continue
        except OSError:
            return
        with peer:
            try:
                peer.settimeout(.25)
                # Drain at most one short chunk so Windows can deliver the
                # refusal before closing. Never interpret client input.
                peer.recv(512)
                peer.sendall(response)
            except OSError:
                continue


def restrict_metrics():
    """Reserve an exclusive loopback endpoint for the life of the process.

    Applies to WinINet users in this process, not a general network sandbox.
    Let the model loader handle failures before constructing any Tasks.
    """
    global _endpoint
    if sys.platform != "win32":
        return
    with _lock:
        if _endpoint is not None:
            return
        endpoint = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            endpoint.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            endpoint.bind(("127.0.0.1", 0))
            endpoint.listen(8)
            Thread(target=_deny_requests, args=(endpoint,), name="otis-local-deny", daemon=True).start()
            _wininet_process_proxy("127.0.0.1:" + str(endpoint.getsockname()[1]))
        except BaseException:
            endpoint.close()
            raise
        _endpoint = endpoint
