import shutil
import subprocess
import json
from pathlib import Path
import zipfile

import pytest


def test_chrome_uses_nullable_shared_core_contract():
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js is required for the shipped Chrome client contract check")
    test = Path(__file__).with_suffix(".cjs")
    transport = test.with_name("test_chrome_transport.cjs")
    result = subprocess.run([node, "--test", str(test), str(transport)], text=True, capture_output=True)
    assert result.returncode == 0, result.stdout + result.stderr


def test_chrome_package_builds_from_another_working_directory(tmp_path):
    if not shutil.which("node"):
        pytest.skip("Node.js is required for the Chrome package build")
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(["bash", str(root / "scripts/package_chrome_extension.sh")],
                            cwd=tmp_path, text=True, capture_output=True)
    assert result.returncode == 0, result.stdout + result.stderr
    archive_path = root / "dist/qsx-strategy-score-chrome-v1.4.1.zip"
    with zipfile.ZipFile(archive_path) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        assert manifest["version"] == "1.4.1"
        assert manifest["background"]["service_worker"] in archive.namelist()
        assert "api-client.js" in archive.namelist()
        for name in manifest["content_scripts"][0]["js"]:
            assert name in archive.namelist()
        assert "README.md" not in archive.namelist()
        assert not any(name.startswith("_metadata/") for name in archive.namelist())
