"""はじめの画面の言語（確認事項 171 回目）: まだ言語を選んでいないときは、PC の表示の言語から決める。
日本語の PC では日本語、それ以外は英語。見分けられないときも英語（日本語を読めない人に、日本語の画面を出さない）"""
from __future__ import annotations

import sys


def test_system_language_env_override(monkeypatch):
    from trapnote import config

    monkeypatch.setattr(config, "_windows_ui_langid", lambda: 0x0411)       # 日本語の Windows でも、環境変数が先
    monkeypatch.setenv(config.LANG_ENV, "en")
    assert config.system_language() == "en"
    monkeypatch.setenv(config.LANG_ENV, " JA ")
    assert config.system_language() == "ja"


def test_system_language_windows(monkeypatch):
    from trapnote import config

    monkeypatch.delenv(config.LANG_ENV, raising=False)
    monkeypatch.setattr(sys, "platform", "win32")
    for langid, want in ((0x0411, "ja"), (0x0409, "en"), (0x0809, "en"), (0x0407, "en"), (0x0804, "en"), (0x0412, "en"), (0x0011, "ja")):
        monkeypatch.setattr(config, "_windows_ui_langid", lambda v=langid: v)
        assert config.system_language() == want, hex(langid)

    def broken():
        raise OSError("no kernel32")

    monkeypatch.setattr(config, "_windows_ui_langid", broken)               # 見分けられないときは英語
    assert config.system_language() == "en"
    monkeypatch.setenv(config.LANG_ENV, "xx")                               # 読めない値は、ないものとして扱う
    monkeypatch.setattr(config, "_windows_ui_langid", lambda: 0x0411)
    assert config.system_language() == "ja"


def test_system_language_posix(monkeypatch):
    from trapnote import config

    monkeypatch.delenv(config.LANG_ENV, raising=False)
    monkeypatch.setattr(sys, "platform", "darwin")
    for k in ("LC_ALL", "LC_MESSAGES", "LANG"):
        monkeypatch.delenv(k, raising=False)
    assert config.system_language() == "en"                                 # 何も分からなければ英語
    monkeypatch.setenv("LANG", "ja_JP.UTF-8")
    assert config.system_language() == "ja"
    monkeypatch.setenv("LANG", "en_JP.UTF-8")                               # 表示は英語、地域が日本
    assert config.system_language() == "en"
    monkeypatch.setenv("LANG", "ja_JP.UTF-8")
    monkeypatch.setenv("LC_ALL", "C")                                       # LC_ALL が先
    assert config.system_language() == "en"
    monkeypatch.setenv("LC_ALL", "")
    monkeypatch.setenv("LC_MESSAGES", "de_DE.UTF-8")                        # LC_MESSAGES は LANG より先
    assert config.system_language() == "en"
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setenv("LC_MESSAGES", "ja_JP.utf8")
    assert config.system_language() == "ja"


def test_settings_language_default_and_saved(tmp_path, monkeypatch):
    """設定に言語がなければ PC の表示の言語。選んだ言語（保存してあるもの）は、PC の言語より先"""
    from trapnote import config, lang

    f = tmp_path / "settings.json"
    monkeypatch.setattr(config, "SETTINGS_FILE", f)
    assert config.DEFAULTS["language"] == ""
    for system in ("en", "ja"):
        monkeypatch.setenv(config.LANG_ENV, system)
        if f.exists():
            f.unlink()
        assert config.startup_language() == system
        s = config.Settings()
        assert s.get("language") == system and lang.language() == system
        assert not f.exists()                                               # 読んだだけでは保存しない
        for saved in ("ja", "en"):
            config.write_json(f, {"language": saved})
            assert config.startup_language() == saved
            assert config.Settings().get("language") == saved and lang.language() == saved
        for broken in ("", "fr", None, 3):
            config.write_json(f, {"language": broken})
            assert config.startup_language() == system
            assert config.Settings().get("language") == system
    # 画面で選ぶと保存され、次からは、それを使う
    monkeypatch.setenv(config.LANG_ENV, "en")
    f.unlink()
    s = config.Settings()
    assert s.update({"language": "ja"})["language"] == "ja" and lang.language() == "ja"
    assert config.read_json(f, {})["language"] == "ja"
    assert config.Settings().get("language") == "ja"
    assert s.update({"language": "zz"})["language"] == "en"                 # 読めない値は、PC の言語に戻る
    assert lang.T("日本語", "English") == "English"
    lang.set_language("ja")
    assert lang.T("日本語", "English") == "日本語"


def test_page_html_carries_language(monkeypatch):
    """ページは、いまの言語と版を埋めて出す（読み込んだ瞬間から、その言語で出すため）。下書きの文字は、言語を当てるまで見せない"""
    from trapnote import lang, server

    for name in ("index.html", "search.html"):
        for lg in ("en", "ja"):
            html = server.page_html(name, lg)
            assert f'<html lang="{lg}">' in html and f'window.TN_LANG = "{lg}";' in html
            assert "__LANG__" not in html and "__V__" not in html and "__EDITION__" not in html
            assert '<body style="visibility:hidden">' in html and "document.body.style.visibility = ''" in html
            assert html.index("applyLang();") < html.index("document.body.style.visibility = ''")
    assert 'window.TN_EDITION = "public";' in server.page_html("index.html", "en")
    lang.set_language("en")
    assert '<html lang="en">' in server.page_html("index.html", None)      # 言語が渡されなければ、サーバーのいまの言語
    lang.set_language("ja")
    assert '<html lang="ja">' in server.page_html("index.html", "xx")


def test_scripts_do_not_fall_back_to_japanese():
    """画面の台本は、言語が分からないときに日本語を既定にしない"""
    import os

    static = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
    for name in ("i18n.js", "app.js", "search.js"):
        src = open(os.path.join(static, name), encoding="utf-8").read()
        assert "|| 'ja';" not in src.replace("I18N.ja", ""), name
        assert "let LANG = 'ja'" not in src, name
