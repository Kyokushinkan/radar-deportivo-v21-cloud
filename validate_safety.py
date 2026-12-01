import sys
import os
import sqlite3
import socket
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "base"))

from safety91 import install

outside = Path(tempfile.gettempdir()).resolve()
external = outside / "radar_external_test.sqlite3"

install()

passed = 0

def check(name, fn):
    global passed
    fn()
    passed += 1
    print(f"SAFETY_TEST={name}|PASS")

def blocked(fn):
    try:
        fn()
    except PermissionError:
        return
    raise AssertionError("Expected PermissionError")

def internal_db():
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        db = Path(tmp) / "synthetic.sqlite3"
        with sqlite3.connect(db) as con:
            con.execute("CREATE TABLE test (id INTEGER)")
        con = sqlite3.connect(
            db.as_uri() + "?mode=ro&immutable=1",
            uri=True
        )
        try:
            assert con.execute(
                "PRAGMA quick_check"
            ).fetchone()[0] == "ok"
        finally:
            con.close()

def memory_db():
    con = sqlite3.connect(":memory:")
    con.close()

check("LOCAL_URI", internal_db)
check("MEMORY_DB", memory_db)

check("EXTERNAL_URI", lambda: blocked(
    lambda: sqlite3.connect(
        external.as_uri() + "?mode=ro", uri=True
    )
))

check("EXTERNAL_PATH", lambda: blocked(
    lambda: sys.audit("sqlite3.connect", str(external))
))

check("REMOTE_URI", lambda: blocked(
    lambda: sys.audit(
        "sqlite3.connect", "file://remote/test.sqlite3"
    )
))

check("EMPTY_URI", lambda: blocked(
    lambda: sys.audit("sqlite3.connect", "file:")
))

check("NUL_URI", lambda: blocked(
    lambda: sys.audit("sqlite3.connect", "file:/tmp/%00")
))

check("EXTERNAL_WRITE", lambda: blocked(
    lambda: sys.audit(
        "open", str(external), "w", os.O_WRONLY
    )
))

check("DNS", lambda: blocked(
    lambda: socket.getaddrinfo("localhost", 80)
))

check("SUBPROCESS", lambda: blocked(
    lambda: sys.audit(
        "subprocess.Popen", "synthetic", [], None, None
    )
))

check("EXTERNAL_MUTATION", lambda: blocked(
    lambda: sys.audit("os.remove", str(external), -1)
))

check("SYMLINK", lambda: blocked(
    lambda: sys.audit("os.symlink", "a", "b", -1)
))

assert passed == 12
print("SAFETY91_LINUX=12/12")
