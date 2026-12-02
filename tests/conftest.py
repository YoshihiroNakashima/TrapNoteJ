"""試験の共通の準備。

言語: 試験は、日本語の文（エラーの文、処理の結果の文）を見ているものが多いので、どの計算機でも日本語で流す。
言語を選んでいないときは、PC の表示の言語から決まる（trapnote/config.py の system_language。確認事項 171 回目）ので、
ここで決め打ちにしておかないと、英語の計算機（GitHub の試験用の計算機など）で結果が変わる。
サーバーが出す文の言語（trapnote/lang.py）は、プロセスに 1 つなので、前の試験が変えたままにならないように、試験ごとに日本語に戻す。
言語そのものの試験は tests/test_language.py。
"""
import os

import pytest

os.environ["TRAPNOTE_LANG"] = "ja"


@pytest.fixture(autouse=True)
def _japanese_messages():
    from trapnote import lang

    lang.set_language("ja")
    yield
    lang.set_language("ja")
