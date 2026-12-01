import sys
import platform
import sqlite3
import importlib
import importlib.metadata

print("=== RADAR V21 LINUX VALIDATION ===")

assert sys.platform == "linux"
assert sys.version_info[:2] == (3, 14)

print("PYTHON=" + sys.version)
print("PLATAFORMA=" + platform.platform())

expected = {
    "streamlit": "1.67.0",
    "pandas": "3.1.1",
    "altair": "6.3.0",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "requests": "2.34.2",
    "packaging": "26.3"
}

for name, version in expected.items():
    importlib.import_module(name)
    actual = importlib.metadata.version(name)
    assert actual == version
    print(f"DEPENDENCIA={name}|{actual}|PASS")

with sqlite3.connect(":memory:") as con:
    con.execute("CREATE TABLE synthetic_test (id INTEGER)")
    con.execute("INSERT INTO synthetic_test VALUES (1)")
    assert con.execute(
        "SELECT COUNT(*) FROM synthetic_test"
    ).fetchone()[0] == 1

print("SQLITE_SINTETICO=PASS")

from streamlit.testing.v1 import AppTest

app = AppTest.from_string(
    'import streamlit as st\nst.metric("Radar V21", 21)'
).run()

assert not app.exception
assert app.metric[0].value == "21"

print("STREAMLIT_SINTETICO=PASS")
print("DEPENDENCIAS_LINUX=7/7")
print("VALIDACION_LINUX_SINTETICA=PASS")
