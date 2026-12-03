"""TrapNoteJ: サーバーが出す文の中の、アプリの名前。

TrapNoteJ のプログラムは TrapNote と同じもので、文の中には「TrapNote」と書いてある。その「TrapNote」には 2 つの意味がある:
  ・アプリの名前（「TrapNote is already running」など）                  → TrapNoteJ と出す
  ・プロジェクトの形（「TrapNote フォルダ」、「TrapNote のプロジェクト」など） → そのまま出す（形は TrapNote と同じで、どちらのアプリでも開ける）

文そのものを書き換えると、TrapNote の変更を取り込むたびに食い違う。そこで、アプリの名前の意味で「TrapNote」と言っている文を
ここに並べておき、出すとき（lang.T）に、名前だけを置き換える。画面の文（static/i18n*.js）は、static/brand.js が同じことをする。

決まり（tests/test_trapnotej.py が見ている）: T() と N() に渡す文で「TrapNote」を含むものは、下の APP_TEXTS か APP_PARTS（アプリの名前）、
または試験の側の一覧（プロジェクトの形）の、どちらかに入れる。TrapNote から新しい文を取り込んだときは、どちらの意味かを決めて、足す。
"""
from __future__ import annotations

from . import APP_NAME

# 文そのもの（T に渡す文字列と同じもの。%s などの入る所は、そのまま）
APP_TEXTS = (
    "設定・状態・ログを置くフォルダ（既定は TrapNote/data）",
    "folder for settings, state and logs (default: TrapNote/data)",
    "Could not ask the running TrapNote to quit: %s",
    "TrapNote is already running; opening its window",
    "A running TrapNote (%s; edition: %s) is busy, so it is not stopped (%s). Opening its window",
    "Stopping the running TrapNote (%s; edition: %s) and starting %s+%s (edition: %s)",
    "Opening the TrapNote window: %s (%s). Keep this terminal open while TrapNote is running",
    "TrapNote is running at http://%s:%d/",
    "TrapNote has quit",
    "アプリのフォルダ（TrapNote）にはプロジェクトを作れません。別のフォルダを指定してください",
    "A project cannot be created in the application folder (TrapNote). Choose another folder",
)
# 文の一部分（f 文字列のように、T に渡すときには、もう値が入っている文のため）
APP_PARTS = (
    "Install TrapNote again",
)

_OLD = "TrapNote"
_MAP = {s: s.replace(_OLD, APP_NAME) for s in APP_TEXTS}
_PARTS = tuple((p, p.replace(_OLD, APP_NAME)) for p in APP_PARTS)


def brand(s: str) -> str:
    """文 s が、アプリの名前の意味で「TrapNote」と言っていれば、名前を APP_NAME にして返す。それ以外は、そのまま"""
    if _OLD not in s:
        return s
    r = _MAP.get(s)
    if r is not None:
        return r
    for old, new in _PARTS:
        if old in s:
            s = s.replace(old, new)
    return s
