import sys
import os
import json
import math
import hashlib
import resource
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "base"
PORTAL = BASE / "portal_integrado"
PAGES = PORTAL / "pages"
TENNIS = BASE / "radar_v21"
DOUBLES = TENNIS / "B44_LIVE12"
FOOTBALL = PORTAL / "radar_v174"

manifest = json.loads(
    (ROOT / "MANIFEST_CLOUD_EXPERIMENTAL.json")
    .read_text(encoding="utf-8-sig")
)

assert len(manifest) == 15

for item in manifest:
    p = ROOT / item["archivo"]
    assert p.resolve().is_relative_to(ROOT)
    assert p.stat().st_size == item["bytes"]
    assert hashlib.sha256(
        p.read_bytes()
    ).hexdigest() == item["SHA256"].lower(), str(p)

print("MANIFIESTO_LINUX=15/15|PASS", flush=True)

for p in (
    BASE, TENNIS, DOUBLES,
    FOOTBALL, FOOTBALL / "tests"
):
    sys.path.insert(0, str(p))

from safety91 import install
install()

assert getattr(sys, "_guard91_installed", False)
print("SAFETY91=ACTIVO", flush=True)

from streamlit.testing.v1 import AppTest

loader = unittest.TestLoader()
total = 0

for module, expected in (
    ("test_radar_live", 34),
    ("test_b44_live12", 21),
    ("test_modelo_poisson_v17", 28)
):
    suite = loader.loadTestsFromName(module)
    assert suite.countTestCases() == expected

    result = unittest.TextTestRunner(
        verbosity=1
    ).run(suite)

    assert result.wasSuccessful()
    assert not result.skipped
    assert not result.expectedFailures

    total += result.testsRun

    print(f"MOTOR={module}|PASS={expected}/{expected}")

assert total == 83
print("MOTORES_LINUX=83/83")

def clean(at):
    assert not at.exception, str(at.exception)
    assert not at.error, str(at.error)

def open_page(name):
    at = AppTest.from_file(
        str(PAGES / name),
        default_timeout=120
    ).run()
    clean(at)
    return at

def click(at, label):
    next(
        b for b in at.button if b.label == label
    ).click().run()
    clean(at)

def metrics(at):
    return {m.label: m.value for m in at.metric}

at = AppTest.from_file(
    str(PORTAL / "app_cloud.py"),
    default_timeout=120
).run()

clean(at)
print("UI01_NAVEGACION=PASS")

for i, name in enumerate((
    "inicio_cloud.py",
    "singles_cloud.py",
    "radar_dobles_v21.py",
    "futbol_cloud.py",
    "auditoria_cloud.py"
), start=2):
    open_page(name)
    print(f"UI{i:02d}_{name}=PASS")

at = open_page("singles_cloud.py")
click(at, "Ejecutar motores")
m = metrics(at)

assert "Monte Carlo A" in m
assert abs(float(m["Markov A"].rstrip("%"))-50) < 0.01

print("UI07_SINGLES=PASS")

at = open_page("singles_cloud.py")

for x in at.number_input:
    if x.label == "Puntos al saque ganados":
        x.set_value(8)
    if x.label == "Puntos al saque perdidos":
        x.set_value(2)

click(at, "Actualizar Bayes")
m = metrics(at)

assert abs(float(
    m["Probabilidad posterior al saque"].rstrip("%")
)-60) < 0.01

print("UI08_BAYES=PASS")

at = open_page("radar_dobles_v21.py")
click(at, "Ejecutar motores")

assert "Diferencia entre motores" in metrics(at)

print("UI09_DOBLES=PASS")

at = open_page("futbol_cloud.py")
click(at, "Calcular escenario")

value = float(
    metrics(at)["Local marca al menos un gol"].rstrip("%")
)

assert abs(value-100*(1-math.exp(-1.5))) < 0.02
assert len(at.dataframe) >= 1

print("UI10_POISSON=PASS")
print("INTERFAZ_LINUX=10/10")

peak = resource.getrusage(
    resource.RUSAGE_SELF
).ru_maxrss / 1024

print(f"RAM_PICO_APPTEST_LINUX_MiB={peak:.2f}")
print("VALIDACION_PORTAL_LINUX=PASS")