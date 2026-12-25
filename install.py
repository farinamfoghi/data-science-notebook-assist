#!/usr/bin/env python3
"""Install or open Farinam Data Studio in a separate VS Code instance."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import venv
from xml.etree import ElementTree
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
BUNDLE = HERE / "bundle"


EXTENSION_ID = "farinamfoghi.data-science-notebook-assist"
STUDIO_RELEASE = "1.0.9"


def extension_release(vsix: Path | None = None, expected_tag: str | None = None) -> str:
    """Read the installer release from the same package that VS Code installs."""
    with ZipFile(vsix or BUNDLE / "data-science-notebook-assist.vsix") as package:
        manifest = json.loads(package.read("extension/package.json"))
        metadata = ElementTree.fromstring(package.read("extension.vsixmanifest"))
    identity = metadata.find(".//{*}Identity")
    version = manifest["version"]
    if (identity is None or manifest["publisher"] + "." + manifest["name"] != EXTENSION_ID
            or identity.get("Publisher", "") + "." + identity.get("Id", "") != EXTENSION_ID
            or identity.get("Version") != version):
        raise RuntimeError("The VSIX identity or release does not match its extension manifest.")
    if expected_tag and expected_tag != "v" + version:
        raise RuntimeError(f"GitHub tag {expected_tag} does not match VSIX release {version}.")
    return version


def default_root() -> Path:
    if sys.platform == "darwin":
        data = Path.home() / "Library" / "Application Support"
    elif os.name == "nt":
        data = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    else:
        data = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return data / "Farinam" / "Data Studio"


def find_code(explicit: Path | None) -> Path:
    if explicit is not None:
        if explicit.is_file():
            return explicit.expanduser().resolve()
        raise RuntimeError(f"VS Code command not found: {explicit}")
    candidates = [shutil.which("code")]
    if sys.platform == "darwin":
        bin_path = Path("Visual Studio Code.app/Contents/Resources/app/bin/code")
        candidates.extend([Path("/Applications") / bin_path, Path.home() / "Applications" / bin_path])
    elif os.name == "nt":
        candidates.extend(
            Path(os.environ[key]) / subdir / "Microsoft VS Code" / "bin" / "code.cmd"
            for key, subdir in (("LOCALAPPDATA", "Programs"), ("ProgramFiles", ""))
            if key in os.environ
        )
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return Path(candidate)
    raise RuntimeError("Install Visual Studio Code Desktop first, or pass --code followed by its CLI path.")


def studio_env(root: Path) -> dict[str, str]:
    env = os.environ.copy()
    env["IPYTHONDIR"] = str(root / "ipython")
    env["JUPYTER_PATH"] = str(root / "python" / "share" / "jupyter")
    return env


def code_command(code: Path, root: Path) -> list[str]:
    return [str(code), "--user-data-dir", str(root / "vscode"), "--extensions-dir", str(root / "extensions")]


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def copy_if_missing(source: Path, destination: Path) -> None:
    if not destination.exists():
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)


def update_settings(path: Path, python: Path) -> None:
    if not path.exists():
        settings = json.loads((BUNDLE / "settings.json").read_text(encoding="utf-8"))
        settings["python.defaultInterpreterPath"] = str(python)
    else:
        try:
            settings = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print("Keeping the existing Studio settings file, including its comments and formatting.")
            return
        defaults = {
            "python.analysis.autoImportCompletions": False,
            "chat.disableAIFeatures": True,
            "dataWrangler.startInEditModeForNotebookEntrypoints": False,
        }
        missing = {key: value for key, value in defaults.items() if key not in settings}
        if not missing:
            return
        settings.update(missing)
    write_json(path, settings)


def update_snippet(source: Path, target: Path, upgrades: dict[str, str]) -> None:
    if not target.exists():
        copy_if_missing(source, target)
        return
    try:
        existing = json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        print(f"Custom snippet file left unchanged: {target.name}")
        return
    defaults = json.loads(source.read_text(encoding="utf-8"))
    changed = False
    # Match the full previous snippet so upgrades preserve user edits.
    for name, snippet in list(existing.items()):
        encoded = json.dumps([name, snippet], ensure_ascii=False, sort_keys=True).encode("utf-8")
        replacement = upgrades.get(hashlib.sha256(encoded).hexdigest())
        if replacement is None or (replacement != name and replacement in existing):
            continue
        if replacement != name:
            del existing[name]
        existing[replacement] = defaults[replacement]
        changed = True
    for name, template in defaults.items():
        current = existing.get(name)
        if (isinstance(current, dict) and current.get("prefix") and template.get("prefix") == ""
                and {key: value for key, value in current.items() if key != "prefix"} ==
                    {key: value for key, value in template.items() if key != "prefix"}):
            current["prefix"] = ""
            changed = True
    if changed:
        write_json(target, existing)


def write_launcher(root: Path) -> Path:
    bootstrap = root / "launch.py"
    if bootstrap != Path(__file__).resolve():
        shutil.copyfile(Path(__file__), bootstrap)
    args = [sys.executable, str(bootstrap), "--root", str(root), "--open"]
    if os.name == "nt":
        script = root / "Open Data Studio.cmd"
        command = " ".join('"' + arg.replace("%", "%%") + '"' for arg in args)
        script.write_text("@echo off\n" + command + '\nif errorlevel 1 pause\n', encoding="utf-8")
    else:
        script = root / ("Open Data Studio.command" if sys.platform == "darwin" else "open-data-studio.sh")
        script.write_text("#!/bin/sh\nexec " + shlex.join(args) + "\n", encoding="utf-8")
        script.chmod(0o755)
    return script


def open_studio(root: Path, code: Path, target: Path | None = None) -> None:
    if not (root / "installation.json").is_file():
        raise RuntimeError("Studio is not installed yet. Run install.py from the downloaded kit.")
    args = ["--new-window"]
    if target is not None:
        args.append(str(target.expanduser().resolve()))
    subprocess.run(code_command(code, root) + args, env=studio_env(root), check=True)


def install_packages(python: Path) -> None:
    try:
        subprocess.run([str(python), "-m", "pip", "--disable-pip-version-check", "install",
                        "--only-binary=:all:", "-r", str(BUNDLE / "requirements.txt")], check=True)
    except subprocess.CalledProcessError as error:
        raise RuntimeError(
            "Package installation failed. If pip reports that a wheel is unavailable, "
            "rerun the installer with Python 3.13 and a fresh --root folder. "
            "If pip reports a network error, restore access to PyPI and retry."
        ) from error


def install(root: Path, code: Path) -> Path:
    if not BUNDLE.is_dir():
        raise RuntimeError("Extract the entire ZIP before running install.py.")
    if sys.version_info < (3, 11):
        raise RuntimeError("Use Python 3.11 or newer. Python 3.13 was tested with this kit.")
    release = extension_release()
    root.mkdir(parents=True, exist_ok=True)
    environment = root / "python"
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.is_file():
        print("Creating the Studio Python environment...", flush=True)
        venv.EnvBuilder(with_pip=True).create(environment)
    print("Installing Python packages...", flush=True)
    install_packages(python)

    user = root / "vscode" / "User"
    update_settings(user / "settings.json", python)
    copy_if_missing(BUNDLE / "keybindings.json", user / "keybindings.json")
    snippet_upgrades = json.loads((BUNDLE / "snippet-upgrades.json").read_text(encoding="utf-8"))
    for snippet in sorted((BUNDLE / "snippets").iterdir()):
        update_snippet(snippet, user / "snippets" / snippet.name, snippet_upgrades.get(snippet.name, {}))

    profile = root / "ipython" / "profile_default"
    (profile / "startup").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(BUNDLE / "startup.py", profile / "startup" / "91-studio-columns.py")
    shutil.copyfile(BUNDLE / "pandas_column_completion.py", profile / "pandas_column_completion.py")
    write_json(environment / "share/jupyter/kernels/data-science/kernel.json", {
        "argv": [str(python), "-m", "ipykernel_launcher", "-f", "{connection_file}"],
        "display_name": "Python (Farinam Data Studio)",
        "language": "python",
        "env": {"IPYTHONDIR": str(root / "ipython")},
    })
    print("Installing the VS Code extensions...", flush=True)
    extensions = (BUNDLE / "extensions.txt").read_text(encoding="utf-8").split()
    command = code_command(code, root)
    env = studio_env(root)
    installed = subprocess.check_output(command + ["--list-extensions"], env=env, text=True)
    installed_ids = set(installed.lower().splitlines())
    missing = [extension for extension in extensions if extension.lower() not in installed_ids]
    if missing:
        flags = [part for extension in missing for part in ("--install-extension", extension)]
        subprocess.run(command + flags, env=env, check=True)
    subprocess.run(command + ["--install-extension", str(BUNDLE / "data-science-notebook-assist.vsix"), "--force"],
                   env=env, check=True)
    legacy = "farinam-local.pandas-function-completion"
    if legacy in installed_ids:
        subprocess.run(command + ["--uninstall-extension", legacy], env=env, check=True)

    shutil.copyfile(HERE / "LICENSE", root / "Farinam Data Studio License.txt")
    launcher = write_launcher(root)
    write_json(root / "installation.json", {"code": str(code), "studio": 1, "studio_release": STUDIO_RELEASE, "release": release})
    return launcher


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-release", metavar="TAG", help="Check the packaged extension against its GitHub tag.")
    parser.add_argument("--root", type=Path, default=default_root())
    parser.add_argument("--code", type=Path)
    parser.add_argument("--open", action="store_true", help="Open the installed Studio without reinstalling.")
    parser.add_argument("--no-open", action="store_true", help="Install without opening a window.")
    parser.add_argument("target", type=Path, nargs="?", help="Optional notebook, file, or folder to open.")
    args = parser.parse_args()
    if args.check_release:
        print(extension_release(expected_tag=args.check_release))
        return
    root = args.root.expanduser().resolve()
    if args.open:
        marker = root / "installation.json"
        if not marker.is_file():
            raise RuntimeError("Studio is not installed yet. Run install.py from the downloaded kit.")
        preferred = args.code or Path(json.loads(marker.read_text(encoding="utf-8"))["code"])
        code = find_code(preferred if preferred.is_file() else args.code)
    else:
        code = find_code(args.code)
        launcher = install(root, code)
        print(f"Farinam Data Studio by Farinam Foghi is installed. Open it again with {launcher}", flush=True)
    if not args.no_open:
        open_studio(root, code, args.target)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"Data Studio: {error}", file=sys.stderr)
        sys.exit(1)
