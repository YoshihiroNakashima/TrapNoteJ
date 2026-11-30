"""Mac 用の配布ファイル（install-mac.command、start-mac.command、installer/build_mac_zip.py）の試験。
Mac がなくても確かめられること: 台本の形（sh、LF）、構文、何も入れない実行（--dry-run）で流れる命令、zip の中身と権限。
実際に Mac に入れて動かす確認は、.github/workflows/mac-package.yml（GitHub の Mac）で行う。"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import zipfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = ("install-mac.command", "start-mac.command")
SH = shutil.which("sh") or shutil.which("bash")


def _read(name: str) -> bytes:
    with open(os.path.join(ROOT, name), "rb") as fh:
        return fh.read()


@pytest.mark.parametrize("name", SCRIPTS)
def test_scripts_are_posix_sh_with_lf(name):
    data = _read(name)
    assert data.startswith(b"#!/bin/sh\n")
    text = data.decode("utf-8")
    if "\r" in text:                    # Windows で core.autocrlf が効いた作業用フォルダでは CRLF になる。zip に入れるときに LF にする（下の試験）
        pytest.skip("この作業用フォルダでは改行が CRLF（リポジトリの中と zip の中は LF）")
    for bad in ("[[", "function ", "declare ", "local ", "${!", "<<<", "&>"):     # bash だけの書き方（macOS の sh は古い bash、Linux の sh は dash）
        assert bad not in text, bad


@pytest.mark.skipif(SH is None, reason="sh がない")
@pytest.mark.parametrize("name", SCRIPTS)
def test_scripts_parse(tmp_path, name):
    p = tmp_path / name
    p.write_bytes(_read(name).replace(b"\r\n", b"\n"))
    r = subprocess.run([SH, "-n", str(p)], capture_output=True)
    assert r.returncode == 0, r.stderr.decode("utf-8", "replace")


def _copy_app(dst) -> str:
    """台本が見るものだけを置いた、仮の TrapNote のフォルダ（ASCII だけのパス）"""
    app = os.path.join(str(dst), "app")
    os.makedirs(os.path.join(app, "env"))
    for n in SCRIPTS:
        with open(os.path.join(app, n), "wb") as fh:
            fh.write(_read(n).replace(b"\r\n", b"\n"))
    open(os.path.join(app, "app.py"), "w").close()
    shutil.copyfile(os.path.join(ROOT, "env", "trapnote-env.yml"), os.path.join(app, "env", "trapnote-env.yml"))
    return app


def _sh_path(p: str) -> str:
    return p.replace("\\", "/")


@pytest.mark.skipif(SH is None, reason="sh がない")
def test_install_dry_run_lists_the_commands(tmp_path):
    if any(ord(c) > 127 or c == " " for c in str(tmp_path)):
        pytest.skip("一時フォルダの場所に空白や ASCII でない文字がある")
    app = _copy_app(tmp_path)
    env = dict(os.environ, TRAPNOTE_FAKE_MAC="1", LANG="en_US.UTF-8", LC_ALL="", HOME=_sh_path(str(tmp_path / "home")))
    os.makedirs(tmp_path / "home")
    r = subprocess.run([SH, _sh_path(os.path.join(app, "install-mac.command")), "--dry-run", "--own-conda", "--no-shortcut"],
                       capture_output=True, env=env, cwd=str(tmp_path))
    out = r.stdout.decode("utf-8", "replace")
    assert r.returncode == 0, out + r.stderr.decode("utf-8", "replace")
    assert "[dryrun] curl " in out and "Miniforge3-MacOSX-arm64.sh" in out
    assert "/miniforge3/bin/conda create -y -n trapnote --override-channels -c conda-forge python=3.11 pip" in out
    for req in ("    --extra-index-url https://download.pytorch.org/whl/cu128", "    torch>=2.6", "    speciesnet==5.0.6", "    setuptools<81"):
        assert req + "\n" in out, req                 # env/trapnote-env.yml の pip の部分（行の後ろの説明は落とす）
    assert "-m pip install --no-cache-dir --disable-pip-version-check -r " in out and "/install-requirements.txt" in out
    assert "-m pip install --no-cache-dir --disable-pip-version-check --no-deps megadetector==10.0.28" in out
    assert "(no launcher)" in out and "Done." in out
    for made in ("miniforge3", ".trapnote-python", "install-requirements.txt"):         # --dry-run は、記録のほかに何も作らない
        assert not os.path.exists(os.path.join(app, made)), made
    with open(os.path.join(app, "install.log"), encoding="utf-8") as fh:        # 記録にも同じものが残る
        assert "[dryrun] curl " in fh.read()


@pytest.mark.skipif(SH is None, reason="sh がない")
def test_install_refuses_a_path_with_spaces(tmp_path):
    app = _copy_app(tmp_path)
    spaced = os.path.join(str(tmp_path), "my apps")
    os.makedirs(spaced)
    app2 = os.path.join(spaced, "TrapNote")
    shutil.move(app, app2)
    env = dict(os.environ, TRAPNOTE_FAKE_MAC="1", LANG="en_US.UTF-8", LC_ALL="")
    r = subprocess.run([SH, _sh_path(os.path.join(app2, "install-mac.command")), "--dry-run"], capture_output=True, env=env, cwd=str(tmp_path))
    out = r.stdout.decode("utf-8", "replace")
    assert r.returncode == 1 and "FAILED:" in out and "spaces or non-ASCII" in out


@pytest.mark.skipif(SH is None, reason="sh がない")
def test_start_reports_a_missing_environment(tmp_path):
    app = _copy_app(tmp_path)
    home = tmp_path / "home"
    os.makedirs(home)
    env = dict(os.environ, LANG="en_US.UTF-8", LC_ALL="", HOME=_sh_path(str(home)))
    r = subprocess.run([SH, _sh_path(os.path.join(app, "start-mac.command"))], capture_output=True, env=env, cwd=str(tmp_path))
    if r.returncode == 0:
        pytest.skip("この計算機には、決まった場所に環境 trapnote がある")
    assert r.returncode == 1 and b"install-mac.command" in r.stdout


def test_build_mac_zip(tmp_path):
    sys.path.insert(0, os.path.join(ROOT, "installer"))
    try:
        import build_mac_zip
    finally:
        sys.path.pop(0)
    from trapnote import VERSION
    zpath = build_mac_zip.build(ROOT, str(tmp_path))
    assert os.path.basename(zpath) == f"TrapNote-{VERSION}-macOS-apple-silicon.zip"
    with zipfile.ZipFile(zpath) as z:
        names = z.namelist()
        assert all(n.startswith("TrapNote/") for n in names)                   # 展開すると、フォルダ TrapNote ひとつになる
        for must in ("app.py", "trapnote/__init__.py", "static/app.js", "env/trapnote-env.yml", "docs/manual.md", "README.md", "LICENSE",
                     "install-mac.command", "start-mac.command", "VERSION.txt"):
            assert "TrapNote/" + must in names, must
        assert not [n for n in names if n.lower().endswith(".bat") or "/tests/" in n or "/data/" in n or "/worked_example/" in n or "__pycache__" in n]
        assert all(ord(c) < 128 for n in names for c in n)                      # Mac で名前が化けないように、ASCII の名前だけ
        for n in names:
            zi = z.getinfo(n)
            mode = (zi.external_attr >> 16) & 0o777
            assert zi.create_system == 3
            assert mode == (0o755 if n.endswith(".command") else 0o644), (n, oct(mode))
            if n.endswith(".command"):
                data = z.read(n)
                assert data.startswith(b"#!/bin/sh\n") and b"\r" not in data
        assert z.read("TrapNote/VERSION.txt").decode().startswith(VERSION + "  ")
        assert z.read("TrapNote/trapnote/__init__.py") == _read("trapnote/__init__.py")
