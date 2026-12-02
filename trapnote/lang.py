"""サーバーが出す文の言語。画面の言語（設定の language）に合わせる。

  T("日本語の文", "English text")   いまの言語の方を返す

画面の文は static/i18n.js の表にある。ここで扱うのは、サーバーの側で作って画面やターミナルに出す文
（処理の名前、進み具合、エラーの文、起動のときの記録）。言語は config.Settings が決めて、set_language() で知らせる。
"""
from __future__ import annotations

_lang = "ja"


def set_language(lang: str) -> None:
    global _lang
    _lang = "en" if lang == "en" else "ja"


def language() -> str:
    return _lang


def T(ja: str, en: str) -> str:
    return en if _lang == "en" else ja
