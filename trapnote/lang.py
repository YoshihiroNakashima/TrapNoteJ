"""サーバーが出す文の言語。画面の言語（設定の language）に合わせる。

  T("日本語の文", "English text")   いまの言語の方を返す
  N("日本語の文", "English text")   （日本語, 英語）の組のまま持っておく。使う所で T(*組) にする

画面の文は static/i18n.js の表にある。ここで扱うのは、サーバーの側で作って画面やターミナルに出す文
（処理の名前、進み具合、エラーの文、記録）。言語は config.Settings が決めて、set_language() で知らせる。

決まり（tests/test_language.py が見ている）:
  ・利用者に見せる文は、日本語だけで書かない。T(日本語, 英語) で両方を書く。英語の側には日本語を入れない
  ・T は、その文を出すときに呼ぶ。モジュールの読み込みのときや、引数の既定値では呼ばない（そのときの言語で固まるため）。
    読み込みのときに決まる表には N を使う
  ・データ（種名の表、取り込む CSV の見出し、正規表現など）の日本語は、試験の側の一覧に載せる
"""
from __future__ import annotations

from .brand import brand as _brand        # TrapNoteJ: アプリの名前を言う文だけ、名前を TrapNoteJ にして出す

_lang = "ja"


def set_language(lang: str) -> None:
    global _lang
    _lang = "en" if lang == "en" else "ja"


def language() -> str:
    return _lang


def T(ja: str, en: str) -> str:
    return _brand(en if _lang == "en" else ja)


def N(ja: str, en: str) -> tuple[str, str]:
    return (ja, en)
