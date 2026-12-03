"""TrapNote: カメラトラップのデータ管理アプリ

  python app.py                  サーバーを立ててブラウザに画面を開く
  python app.py --no-browser     画面を開かない（URL を表示する）
  python app.py --port 8766      ポートを変える
  python app.py --data-dir DIR   設定・状態・ログの置き場所を変える（試験用）
  python app.py --make-shortcut  デスクトップに起動用のショートカットを作る（Windows）
  python app.py --edition research   版を選ぶ: public（公開版。既定）/ lite（検出と目視の確認まで）/ research（研究用。全部の機能を出す）
                                     版は画面に出す機能だけを変える。プログラムもプロジェクトの形も同じ（起動（研究用）.bat、起動（Lite）.bat）
"""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser

APP_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, APP_DIR)

from trapnote import APP_ID, APP_NAME, VERSION, BUILD, BUILD_TIME    # noqa: E402

log = logging.getLogger("app")

BROWSERS_WIN = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Google\Chrome\Application\chrome.exe"),
]
BROWSERS_MAC = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]


def setup_logging() -> None:
    from trapnote.config import DATA_DIR, LOG_FILE
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if sys.stdout is None or sys.stderr is None:   # pythonw.exe では標準出力がない。モデルの読み込みなどが print / tqdm で落ちないようにファイルへ
        try:
            f = open(DATA_DIR / "console.log", "a", encoding="utf-8", errors="replace", buffering=1)
            if sys.stdout is None:
                sys.stdout = f
            if sys.stderr is None:
                sys.stderr = f
        except Exception:
            pass
    for stream in (sys.stdout, sys.stderr):   # cp932 のコンソールでも日本語で落ちないように
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
    fh.setFormatter(fmt)
    root.addHandler(fh)
    if sys.stderr is not None:
        sh = logging.StreamHandler(sys.stderr)
        sh.setFormatter(fmt)
        root.addHandler(sh)
    for name in ("aiohttp.access", "PIL"):
        logging.getLogger(name).setLevel(logging.WARNING)


def port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if not sys.platform.startswith("win"):
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)      # Linux / Mac: 止めた直後の TIME_WAIT で「使用中」と見ないため（待ち受け中のものは変わらず使用中）。Windows では付けると待ち受け中でも bind できてしまうので付けない
        try:
            s.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def running_info(port: int) -> dict | None:
    """port で動いている TrapNote のこと: ver（版+プログラムの日時）、edition（公開版 / Lite / 研究用。版の切り替えより前のサーバーは None）、
    busy（処理が走っているレーンの名前）。TrapNote でなければ None"""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/ping", timeout=1.5) as r:
            d = json.loads(r.read().decode("utf-8"))
        if d.get("app") != APP_ID:
            return None
        info = dict(ver=f"{d.get('version') or '?'}+{d.get('build') or '0'}", edition=d.get("edition"), busy=d.get("busy"))
    except Exception:
        return None
    if info["busy"] is None:            # 前の版のサーバーは busy を返さない → 処理の一覧を見る
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/jobs", timeout=1.5) as r:
                j = json.loads(r.read().decode("utf-8"))
            info["busy"] = [k for k in ("bg", "archive", "ml", "cross") if (j.get(k) or {}).get("current") or (j.get(k) or {}).get("queued")]
        except Exception:
            info["busy"] = []
    return info


EDITION_NAMES = {"public": APP_NAME, "lite": APP_NAME + " Lite", "research": APP_NAME + "（研究用）"}


def stop_instance(port: int, wait_sec: float = 15.0) -> bool:
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{port}/api/quit", data=b"{}",
                                     headers={"Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(req, timeout=3).read()
    except Exception as e:
        from trapnote.lang import T
        log.warning(T("古いサーバーに終了を頼めません: %s", "Could not ask the running TrapNote to quit: %s"), e)
        return False
    t0 = time.time()
    while time.time() - t0 < wait_sec:
        if port_free(port):
            return True
        time.sleep(0.3)
    return port_free(port)


def find_port(start: int) -> int:
    for p in range(start, start + 50):
        if port_free(p):
            return p
    from trapnote.lang import T
    raise SystemExit(T("空いているポートがありません", "No free port was found"))


def open_browser(url: str) -> str:
    """Edge か Chrome のアプリモード（専用の窓）で開く。なければ既定のブラウザ"""
    cands = BROWSERS_WIN if sys.platform.startswith("win") else (BROWSERS_MAC if sys.platform == "darwin" else [])
    for exe in cands:
        if exe and os.path.isfile(exe):
            try:
                subprocess.Popen([exe, f"--app={url}", "--window-size=1500,920", "--new-window"],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return os.path.basename(exe)
            except Exception as e:
                from trapnote.lang import T
                log.warning(T("%s を起動できません: %s", "Could not start %s: %s"), exe, e)
    webbrowser.open(url)
    return "default"


def make_shortcut(ed: str = "public") -> int:
    """デスクトップに起動用のショートカットを作る。版ごとに名前が違う（TrapNote / TrapNote Lite / TrapNote（研究用））。公開版は引数なし（既定）"""
    from trapnote.lang import T
    if not sys.platform.startswith("win"):
        print(T("ショートカットの作成は Windows だけです", "Shortcuts can be created only on Windows"))
        return 1
    name = EDITION_NAMES.get(ed, APP_NAME)
    extra = "" if ed == "public" else f" --edition {ed}"
    pyw = sys.executable[:-len("python.exe")] + "pythonw.exe" if sys.executable.lower().endswith("python.exe") else sys.executable
    if not os.path.isfile(pyw):
        pyw = sys.executable
    app = os.path.join(APP_DIR, "app.py")
    ico = os.path.join(APP_DIR, "resources", "trapnote.ico")       # TrapNote のアイコン（installer/make_icon.py が作る）。なければ Python のアイコン
    icon = f"{ico},0" if os.path.isfile(ico) else f"{sys.executable},0"
    ps = (
        '[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; '
        '$d = [Environment]::GetFolderPath("Desktop"); '
        '$ws = New-Object -ComObject WScript.Shell; '
        f'$s = $ws.CreateShortcut((Join-Path $d "{name}.lnk")); '
        f'$s.TargetPath = "{pyw}"; '
        f'$s.Arguments = \'"{app}"{extra}\'; '
        f'$s.WorkingDirectory = "{APP_DIR}"; '
        f'$s.IconLocation = "{icon}"; '
        f'$s.Description = "{name}"; '
        '$s.Save(); Write-Output (Join-Path $d "' + name + '.lnk")'
    )
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(T("ショートカットを作れません (could not create the shortcut):", "Could not create the shortcut:"), r.stderr.strip())
        return 1
    print(T("ショートカットを作りました (shortcut created):", "Shortcut created:"), r.stdout.strip())       # インストーラの記録にも出るので、英語も添える
    return 0


def main() -> int:
    from trapnote import lang
    from trapnote.lang import T
    pre = argparse.ArgumentParser(add_help=False)      # 設定の置き場所は、言語を決める前（trapnote.config を読み込む前）に要る
    pre.add_argument("--data-dir")
    d0 = pre.parse_known_args()[0].data_dir
    if d0:
        os.environ["TRAPNOTE_DATA_DIR"] = os.path.abspath(d0)
    from trapnote.config import edition, startup_language
    lang.set_language(startup_language())             # ここから下の文（--help と起動の記録）は、画面の言語に合わせる
    ap = argparse.ArgumentParser(description=APP_NAME)
    ap.add_argument("--port", type=int, help=T("待ち受けポート（既定は設定の 8775）", "port to listen on (default: 8775, from the settings)"))
    ap.add_argument("--no-browser", action="store_true", help=T("ブラウザを開かない", "do not open the browser window (the URL is printed)"))
    ap.add_argument("--make-shortcut", action="store_true", help=T("デスクトップに起動用のショートカットを作る", "create a desktop shortcut (Windows)"))
    ap.add_argument("--data-dir", help=T("設定・状態・ログを置くフォルダ（既定は TrapNote/data）", "folder for settings, state and logs (default: TrapNote/data)"))
    ap.add_argument("--project", help=T("起動時に開くプロジェクト（メディアのルートか TrapNote フォルダ）", "project to open at start (the media root or its TrapNote folder)"))
    ap.add_argument("--edition", choices=["public", "lite", "research"],
                    help=T("版: public（公開版。既定）/ lite（検出と目視の確認まで）/ research（研究用。全部の機能を出す）",
                           "edition: public (default) / lite (detection and manual verification only) / research (all functions)"))
    a = ap.parse_args()
    if a.data_dir:
        os.environ["TRAPNOTE_DATA_DIR"] = os.path.abspath(a.data_dir)
    if a.edition:
        os.environ["TRAPNOTE_EDITION"] = a.edition
    ed = edition()
    setup_logging()
    log.info(T("%s %s（%s 更新）を起動（%s。版: %s）", "Starting %s %s (program updated %s; %s; edition: %s)"), APP_NAME, VERSION, BUILD_TIME, sys.executable, ed)
    if a.make_shortcut:
        return make_shortcut(ed)

    from trapnote.server import Session, serve
    session = Session()
    if session.settings.get("full_speed", True):
        # 窓のないプロセス（pythonw.exe）は、Windows 11 が裏の仕事と見て E コアだけに回す（CPU での検出が何倍も遅くなる）ので、その扱いから外す（確認事項 151 回目）
        from trapnote.paths import no_power_throttling
        if no_power_throttling():
            log.info(T("Windows の電力の絞り込み（裏の仕事を E コアに回す扱い）から、このプロセスを外しました",
                       "This process is exempted from Windows power throttling (which would move background work to the efficiency cores)"))
    port = a.port or int(session.settings["port"])
    if not port_free(port):
        info = running_info(port)
        if info and info["ver"] == f"{VERSION}+{BUILD}" and info["edition"] == ed:
            log.info(T("起動済みのサーバーがあるので、画面だけ開きます", "TrapNote is already running; opening its window"))
            if not a.no_browser:
                open_browser(f"http://127.0.0.1:{port}/")
            return 0
        if info is not None:
            # プログラムの日時か版が違うサーバーが動いている。処理が走っていれば止めない（止めると、その処理が途中で終わる）。画面だけ開いて知らせる
            if info["busy"]:
                log.warning(T("起動済みのサーバー（%s。版: %s）で処理が走っているので、止めません（%s）。画面だけ開きます",
                              "A running TrapNote (%s; edition: %s) is busy, so it is not stopped (%s). Opening its window"),
                            info["ver"], info["edition"] or "?", ", ".join(info["busy"]))
                if not a.no_browser:
                    open_browser(f"http://127.0.0.1:{port}/?wanted={ed}")
                return 0
            log.info(T("起動済みのサーバー（%s。版: %s）を止めて、%s+%s（版: %s）で起動し直します", "Stopping the running TrapNote (%s; edition: %s) and starting %s+%s (edition: %s)"),
                     info["ver"], info["edition"] or "?", VERSION, BUILD, ed)
            if not stop_instance(port):
                port = find_port(port + 1)
        else:
            port = find_port(port + 1)
    url = f"http://127.0.0.1:{port}/"

    def restore():
        p = a.project or session.state.last_project
        if p and os.path.isdir(p):
            try:
                session.open_project(p)
                log.info(T("前回のプロジェクトを開きました: %s", "Opened the last project: %s"), p)
            except Exception as e:
                log.warning(T("前回のプロジェクトを開けません: %s", "Could not open the last project: %s"), e)

    session.io.submit(restore)

    def on_ready(p):
        if not a.no_browser:
            log.info(T("画面を開きます: %s（%s）", "Opening the TrapNote window: %s (%s). Keep this terminal open while TrapNote is running"), url, open_browser(url))
        else:
            print(url, flush=True)

    asyncio.run(serve(session, "127.0.0.1", port, on_ready))
    return 0


if __name__ == "__main__":
    sys.exit(main())
