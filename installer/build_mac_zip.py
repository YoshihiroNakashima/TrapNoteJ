"""TrapNoteJ の Mac 用の配布ファイル（dist/TrapNoteJ-<版>-macOS-apple-silicon.zip）を作る。

使い方（TrapNoteJ のフォルダで。どの OS でも動く。Python だけで足りる）:
    python installer/build_mac_zip.py                 プログラムのフォルダ（この台本の 1 つ上）から作る
    python installer/build_mac_zip.py --src <フォルダ> --out <出す先のフォルダ>

zip の中身は、フォルダ TrapNoteJ ひとつ。入れるのは、Windows のインストーラと同じプログラム（app.py、trapnote/*.py、static/*、resources/*、
env/*、docs/*、README.md、README.en.md、LICENSE）と、Mac 用の 2 つのファイル:
    install-mac.command   ダブルクリックで、Python の環境を作る（Miniforge を取ってきて、conda 環境 trapnote を作る）
    start-mac.command     ダブルクリックで、TrapNoteJ を起動する
Windows 用の *.bat は入れない。Python も torch も含まない小さなファイル（1 MB ほど）で、入れる先の Mac で環境を作る（インターネットが要る）。

zip に書くこと（Windows で作っても、Mac で展開したときに正しくなるように）:
  - *.command には「実行できる」の印（0755）を付ける。ほかは 0644
  - *.command の改行は LF にそろえる（CRLF だと、Mac で「bad interpreter」になって動かない）
  - ファイルの日時は、もとのファイルのもの（入れた先でも、プログラムの日時 = build が同じになる）

作ったあとに、中身の照合用の値（contents-sha256）を出す。VERSION.txt（作った日時が入る）を除く全ファイルの、名前、権限、内容から計算するので、
作った OS や日時が違っても、中身が同じなら同じ値になる（GitHub の Mac で作って試した zip と、公開する zip を比べるのに使う）。
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_installer import DIRS, SKIP_NAMES, TOP_FILES, version_of       # noqa: E402  配るプログラムの範囲と、版の決め方は、Windows のインストーラと同じ

TOP_FOLDER = "TrapNoteJ"
MAC_FILES = ("install-mac.command", "start-mac.command")


def payload_files(src: str) -> list[str]:
    out = [f for f in TOP_FILES if os.path.isfile(os.path.join(src, f))]
    for f in MAC_FILES:
        if not os.path.isfile(os.path.join(src, f)):
            raise SystemExit(f"{f} がありません: {src}")
        out.append(f)
    for d, exts in DIRS.items():
        base = os.path.join(src, d)
        for root, dirs, names in os.walk(base):
            dirs[:] = sorted(x for x in dirs if x not in SKIP_NAMES)
            for n in sorted(names):
                if n.endswith(".pyc") or (exts and not n.lower().endswith(exts)):
                    continue
                out.append(os.path.relpath(os.path.join(root, n), src).replace("\\", "/"))
    return out


def _info(name: str, mtime: float, mode: int) -> zipfile.ZipInfo:
    zi = zipfile.ZipInfo(name, date_time=time.localtime(mtime)[:6])
    zi.compress_type = zipfile.ZIP_DEFLATED
    zi.create_system = 3                              # Unix（展開する側が、下の権限を読む）
    zi.external_attr = (0o100000 | mode) << 16
    return zi


def contents_digest(zpath: str) -> str:
    """zip の中身の照合用の値。VERSION.txt を除く全ファイルの、名前、権限、内容（の SHA-256）を、名前の順に並べて、その SHA-256 を取る。"""
    h = hashlib.sha256()
    with zipfile.ZipFile(zpath) as z:
        for n in sorted(z.namelist()):
            if n == f"{TOP_FOLDER}/VERSION.txt":
                continue
            mode = (z.getinfo(n).external_attr >> 16) & 0o777
            h.update(f"{n}\0{mode:o}\0{hashlib.sha256(z.read(n)).hexdigest()}\n".encode("utf-8"))
    return h.hexdigest()


def build(src: str, out_dir: str) -> str:
    ver, stamp = version_of(src)
    files = payload_files(src)
    os.makedirs(out_dir, exist_ok=True)
    zpath = os.path.join(out_dir, f"TrapNoteJ-{ver}-macOS-apple-silicon.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel in files:
            p = os.path.join(src, rel)
            data = open(p, "rb").read()
            is_cmd = rel.endswith(".command")
            if is_cmd:
                data = data.replace(b"\r\n", b"\n")
            z.writestr(_info(f"{TOP_FOLDER}/{rel}", os.path.getmtime(p), 0o755 if is_cmd else 0o644), data)
        z.writestr(_info(f"{TOP_FOLDER}/VERSION.txt", time.time(), 0o644), f"{ver}  {stamp}\n")
    data = open(zpath, "rb").read()
    print(f"プログラム {ver}（{stamp}）、{len(files)} ファイル")
    print(f"できた: {zpath}  {len(data)} バイト  SHA-256 {hashlib.sha256(data).hexdigest()}")
    print(f"中身の照合用の値（VERSION.txt を除く全ファイルの、名前、権限、内容）: contents-sha256 {contents_digest(zpath)}")
    return zpath


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=os.path.dirname(HERE))
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    src = os.path.abspath(a.src)
    build(src, os.path.abspath(a.out or os.path.join(src, "dist")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
