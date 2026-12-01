import hashlib
import json
import sys
import unittest
from pathlib import Path

root = Path(__file__).resolve().parent
manifest = json.loads(
    (root / "MANIFEST_MOTORES_CI.json").read_text()
)

for rel, expected in manifest.items():
    actual = hashlib.sha256(
        (root / rel).read_bytes()
    ).hexdigest()
    assert actual.upper() == expected.upper(), rel

print("INTEGRIDAD_MOTORES=6/6")

sys.path.insert(0, str(root / "base"))
sys.path.insert(0, str(root / "base/radar_v21"))
sys.path.insert(
    0, str(root / "base/radar_v21/B44_LIVE12")
)

from safety91 import install
install()

assert sys._guard91_installed
print("SAFETY91_ACTIVO=SI")

import test_radar_live
import test_b44_live12

loader = unittest.TestLoader()

for module, expected, label in [
    (test_radar_live, 34, "SINGLES"),
    (test_b44_live12, 21, "DOBLES_GEOGRAFIA")
]:
    suite = loader.loadTestsFromModule(module)
    assert suite.countTestCases() == expected

    result = unittest.TextTestRunner(
        verbosity=2
    ).run(suite)

    assert result.wasSuccessful()
    assert result.testsRun == expected
    assert not result.skipped

    print(f"{label}={expected}/{expected}|PASS")

print("MOTORES_LINUX=55/55")
