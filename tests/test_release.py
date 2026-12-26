import ast
import json
from pathlib import Path
import runpy
import subprocess
import sys
import time
from zipfile import ZipFile

import pytest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import install

VSIX = ROOT / "bundle/data-science-notebook-assist.vsix"


@pytest.fixture(scope="session")
def extension(tmp_path_factory):
    target = tmp_path_factory.mktemp("vsix")
    with ZipFile(VSIX) as package:
        package.extractall(target)
    return target / "extension"


def test_release_matches_documented_version():
    import re

    tag, = set(re.findall(
        r"/releases/download/(v[^/]+)/Data-Science-Notebook-Assist-[\d.]+\.vsix",
        (ROOT / "README.md").read_text(),
    ))
    release = install.extension_release(VSIX, tag)
    guide = (ROOT / "docs/installation.md").read_text()
    assert f"/{tag}/Data-Science-Notebook-Assist-{release}.vsix" in guide
    assert f"/{tag}/Farinam-Data-Studio-Installer-{release}.zip" in guide
    with pytest.raises(RuntimeError, match="does not match"):
        install.extension_release(VSIX, "v0.0.0")


def test_installer_preserves_jsonc(tmp_path):
    settings = tmp_path / "settings.json"
    original = b'{\r\n  // User choice\r\n  "editor.fontSize": 17,\r\n  "custom": "https://example.test/a//b",\r\n}\r\n'
    settings.write_bytes(original)
    install.update_settings(settings, Path("/path/to/python"))
    assert settings.read_bytes() == original


def test_installer_uses_default_only_when_missing(tmp_path):
    settings = tmp_path / "settings.json"
    install.update_settings(settings, Path("/path/to/python"))
    rendered = json.loads(settings.read_text())
    assert rendered["ruff.lineLength"] == 88
    assert rendered["python.defaultInterpreterPath"] == str(Path("/path/to/python"))
    settings.write_text(json.dumps({"chat.disableAIFeatures": False, "editor.fontSize": 17}))
    install.update_settings(settings, Path("/unused/python"))
    rendered = json.loads(settings.read_text())
    assert rendered["chat.disableAIFeatures"] is False
    assert rendered["editor.fontSize"] == 17


def test_wheel_error_explains_recovery(monkeypatch):
    def fail_install(*args, **kwargs):
        raise subprocess.CalledProcessError(1, args[0])

    monkeypatch.setattr(install.subprocess, "run", fail_install)
    with pytest.raises(RuntimeError, match="Python 3.13 and a fresh --root"):
        install.install_packages(Path("/path/to/python"))


def test_readability_is_idempotent(extension):
    improve = runpy.run_path(str(extension / "readability.py"))["improve"]
    code = "import pandas as pd\ncount = 0\nfor value in values:\n    count += value\nprint(count)\n"
    rendered = improve(code)
    assert rendered != code
    assert ast.dump(ast.parse(code)) == ast.dump(ast.parse(rendered))
    assert improve(rendered) == rendered


def test_column_helpers_import_without_ipython(extension):
    helper = """
import builtins, runpy, sys
original = builtins.__import__
def without_ipython(name, *args, **kwargs):
    if name.startswith('IPython'):
        raise ModuleNotFoundError(name)
    return original(name, *args, **kwargs)
builtins.__import__ = without_ipython
scope = runpy.run_path(sys.argv[1])
assert all(callable(scope[key]) for key in ('_probe', '_named_frame', '_method_columns'))
"""
    subprocess.run([sys.executable, "-I", "-B", "-c", helper,
                    str(extension / "column_completion.py")], check=True, timeout=15)


def worker_request(source, request_id, mode=None, **extra):
    left, _, right = source.partition("¦")
    return dict(id=request_id, source=left + right, line=left.count("\n") + 1,
                column=len(left.rsplit("\n", 1)[-1]), mode=mode, **extra)


def run_worker(extension, rows):
    raw = "\n".join(row if isinstance(row, str) else json.dumps(row) for row in rows) + "\n"
    result = subprocess.run([sys.executable, "-I", "-B", "-u", str(extension / "worker.py")],
                            input=raw, text=True, capture_output=True, check=True, timeout=30)
    return [json.loads(line) for line in result.stdout.splitlines()]


def test_worker_recovers_after_malformed_lines(extension):
    rows = run_worker(extension, ["{", "null", '{"id": []}', {"id": 4},
                      worker_request("import math\nmath.sq¦", 5, "library-members", prefix="sq")])
    assert [row["error"] for row in rows[1:-1]] == ["InvalidJSON"] + ["InvalidRequest"] * 3
    assert rows[-1]["id"] == 5
    assert any(item["name"] == "sqrt" for item in rows[-1]["items"])


@pytest.mark.parametrize("kind", ["DataFrame", "Series"])
def test_cold_pandas_chain(extension, kind):
    import os

    constructor = f"pd.{kind}([1])"
    chain = f'df.dropna().sort_values({"by=0" if kind == "DataFrame" else ""}).he¦'
    message = worker_request(f"import pandas as pd\ndf = {constructor}\n{chain}", 1, "library-members", prefix="he")
    with subprocess.Popen([sys.executable, "-I", "-B", "-u", str(extension / "worker.py")],
                          text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as worker:
        try:
            assert "startup" in json.loads(worker.stdout.readline())
            started = time.perf_counter()
            worker.stdin.write(json.dumps(message) + "\n")
            worker.stdin.flush()
            result = json.loads(worker.stdout.readline())
            elapsed = time.perf_counter() - started
        finally:
            worker.terminate()
    assert "head" in {item["name"] for item in result["items"]}
    if os.environ.get("DSNA_ENFORCE_LATENCY"):
        assert elapsed < 0.500, f"Cold {kind} completion took {elapsed:.3f}s"


def test_plotly_barmode_choices(extension):
    setup = "import plotly.express as px\nfig = px.bar(x=['A'], y=[1])\n"
    _, values, keywords = run_worker(extension, [
        worker_request(setup + "fig.update_layout(¦barmode=)", 1, "library-values", key="barmode"),
        worker_request(setup + "fig.update_layout(title_tex¦)", 2, "library-options"),
    ])
    assert {item["value"] for item in values["items"]} == {"group", "stack", "relative", "overlay"}
    assert "title_text" in {item["name"] for item in keywords["items"]}


def test_farinam_lab_completions(extension):
    base = "import farinam_lab as fl\nimport matplotlib.pyplot as plt\n_, ax = plt.subplots()\n"
    cases = [
        worker_request(base + "ax.fl.setup(theme='dark', inte¦)", 1, "library-options"),
        worker_request(base + "ax.fl.setup(¦interactive=)", 2, "library-values", key="interactive"),
        worker_request(base + "ax.fl.to_plotly().update_la¦", 3, "library-members", prefix="update_la"),
        worker_request(base + "g = fl.grid(1, 2)\ng.fl.to_plotly(¦)", 4, "library-options"),
        worker_request(base + "t = fl.g¦", 5, "library-members", prefix="g"),
    ]
    _, options, values, methods, close_options, grid_members = run_worker(extension, cases)
    assert "interactive" in {item["name"] for item in options["items"]}
    assert {item["value"] for item in values["items"]} == {True, False}
    assert "update_layout" in {item["name"] for item in methods["items"]}
    assert "close_mpl" in {item["name"] for item in close_options["items"]}
    ranked = sorted(grid_members["items"], key=lambda item: (item["groupOrder"], item["name"]))
    assert ranked[0]["name"] == "grid"
    assert "grid_api" not in {item["name"] for item in ranked}


def test_optional_catalogs_load_only_when_due(extension):
    script = """
import runpy, sys
worker = runpy.run_path(sys.argv[1])
load = worker['load_catalog']
assert load.cache_info().currsize == 0
source = 'import pandas as pd\\ndf = pd.DataFrame([1])\\ndf.dropna().he'
assert any(item['name'] == 'head' for item in worker['completion_items'](source, 3, 14))
assert load.cache_info().currsize == 0
assert worker['scientific_options']['active_libraries']('import numpy', 1)
assert load.cache_info().currsize == 1
"""
    subprocess.run([sys.executable, "-I", "-B", "-c", script, str(extension / "worker.py")],
                   check=True, timeout=15)
