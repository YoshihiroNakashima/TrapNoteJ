"""TrapNoteJ の決まり（docs/trapnotej.md）。

TrapNoteJ のプログラムは TrapNote と同じもので、違いは、少ない場所にまとめてある。ここでは、その違いが保たれているかと、
文の中の「TrapNote」が、どちらの意味かを決めてあるかを見る:
  ・アプリの名前（「TrapNote は終了しました」など）              → TrapNoteJ と出す（trapnote/brand.py と static/brand.js の一覧）
  ・プロジェクトの形（「TrapNote フォルダ」、「TrapNote のプロジェクト」） → そのまま出す（下の KEEP_PHRASES と KEEP_KEYS）

TrapNote から新しい文を取り込んで、ここが落ちたら、どちらの意味かを決めて、どちらかの一覧に足す。
"""
import ast
import glob
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = "TrapNote"

# サーバーの文（T / N に渡す文）のうち、プロジェクトの形を指す言い回し。これを含む文は、そのまま出す
KEEP_PHRASES = (
    "TrapNote フォルダ", "TrapNote folder",
    "TrapNote のプロジェクト", "TrapNote project",
    "TrapNote の判定ファイル", "TrapNote judgement file",
    "フォルダ名が TrapNote", "named TrapNote",
    "<写す先>/TrapNote", "<destination>/TrapNote",
)
# 画面の文（static/i18n*.js）のうち、プロジェクトの形を指す文の鍵。そのまま出す
KEEP_KEYS = {
    "open_project_tip", "open_help", "create_q", "ex_index",
    "cross_new_help", "cross_sources_help", "cross_sync_tree_note", "cross_add_src_help",
    "tl_prefix_help", "op_tidy_tip", "op_tidy_q", "fo_help", "sub_help", "sub_plan_layout", "vx_mode_project_help",
}


def _read(rel):
    """ファイルの中身。行末は LF にそろえる（Windows で取り出すと、CRLF になっていることがある）"""
    return io.open(os.path.join(ROOT, rel), encoding="utf-8", newline="").read().replace("\r\n", "\n")


def test_identity():
    """名前だけが TrapNoteJ。プロジェクトの形と、動いているアプリを見分ける印は、TrapNote と同じ"""
    import trapnote
    from trapnote import config, project

    assert trapnote.APP_NAME == "TrapNoteJ"
    assert trapnote.APP_ID == "trapnote"                # 起動のときに、動いている TrapNote / TrapNoteJ を見分ける印（変えると、同じフォルダの古いものと入れ替われない）
    assert config.DEFAULTS["port"] == 8775              # TrapNote（8765）とは別（同じ PC で、両方を同時に動かせる）
    assert project.PROJECT_DIRNAME == "TrapNote"        # プロジェクトのフォルダの名前は、変えない（どちらのアプリでも開ける）


def _func_name(f):
    return f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else "")


def _server_texts():
    """app.py と trapnote/*.py で、T() と N() に渡している文のうち、「TrapNote」を含むもの: [(ファイル, 行, 文)]"""
    out = []
    files = [os.path.join(ROOT, "app.py")] + sorted(glob.glob(os.path.join(ROOT, "trapnote", "*.py")))
    for path in files:
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        if rel == "trapnote/brand.py":
            continue
        mod = ast.parse(io.open(path, encoding="utf-8").read())
        seen = set()
        for node in ast.walk(mod):
            if not (isinstance(node, ast.Call) and _func_name(node.func) in ("T", "N")):
                continue
            for arg in node.args:
                for sub in ast.walk(arg):       # f 文字列は、その中の決まった部分を見る
                    if isinstance(sub, ast.Constant) and isinstance(sub.value, str) and OLD in sub.value and id(sub) not in seen:
                        seen.add(id(sub))
                        out.append((rel, sub.lineno, sub.value))
    return out


def test_server_texts_are_classified():
    from trapnote import brand

    texts = _server_texts()
    assert texts
    used_texts, used_parts = set(), set()
    for rel, line, s in texts:
        where = "%s:%d: %r" % (rel, line, s)
        whole = s in brand.APP_TEXTS
        parts = [p for p in brand.APP_PARTS if p in s]
        keep = [p for p in KEEP_PHRASES if p in s]
        assert whole or parts or keep, "「TrapNote」がどちらの意味かを、まだ決めていない文（tests/test_trapnotej.py の先頭を見る）: " + where
        assert not ((whole or parts) and keep), "アプリの名前の一覧と、プロジェクトの形の言い回しの、両方に当たる文: " + where
        if whole:
            used_texts.add(s)
            continue
        rest = s
        for p in parts + keep:
            rest = rest.replace(p, "")
        assert OLD not in rest, "一覧の言い回しのほかにも「TrapNote」がある文: " + where
        used_parts.update(parts)
    assert set(brand.APP_TEXTS) == used_texts, sorted(set(brand.APP_TEXTS) - used_texts)        # 使っていない文が、一覧に残っていない
    assert set(brand.APP_PARTS) == used_parts, sorted(set(brand.APP_PARTS) - used_parts)
    assert len(set(brand.APP_TEXTS)) == len(brand.APP_TEXTS)


def test_brand_changes_only_the_app_name():
    from trapnote import brand, lang

    for s in brand.APP_TEXTS:
        assert brand.brand(s) == s.replace("TrapNote", "TrapNoteJ") and "TrapNoteJ" in brand.brand(s)
        assert brand.brand(brand.brand(s)) == brand.brand(s)                                    # 2 回通しても、同じ
    for s in ("TrapNote の判定ファイルではありません", "This is not a TrapNote judgement file", "プロジェクトのフォルダ名が TrapNote のものは整える対象ではありません", "種が見つかりません"):
        assert brand.brand(s) == s                                                              # プロジェクトの形の文と、関係のない文は、そのまま
    assert brand.brand("x is not installed. Install TrapNote again, or run this") == "x is not installed. Install TrapNoteJ again, or run this"
    lang.set_language("en")
    assert lang.T("TrapNote は終了しました", "TrapNote has quit") == "TrapNoteJ has quit"
    assert lang.T("TrapNote の判定ファイルではありません", "This is not a TrapNote judgement file") == "This is not a TrapNote judgement file"
    lang.set_language("ja")
    assert lang.T("アプリのフォルダ（TrapNote）にはプロジェクトを作れません。別のフォルダを指定してください",
                  "A project cannot be created in the application folder (TrapNote). Choose another folder") \
        == "アプリのフォルダ（TrapNoteJ）にはプロジェクトを作れません。別のフォルダを指定してください"


# 鍵: '文' / 鍵: "文" / 鍵: `文`
_PAIR = re.compile(r"""(?<![\w$])([A-Za-z_][\w$]*)\s*:\s*(?:'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)"|`((?:[^`\\]|\\.)*)`)""")


def _screen_keys():
    """画面の文の表（static/i18n*.js）で、「TrapNote」を含む文の鍵"""
    keys, n = set(), 0
    for name in ("i18n.js", "i18n_public.js", "i18n_search.js"):
        src = _read("static/" + name)
        for m in _PAIR.finditer(src):
            val = next((g for g in m.groups()[1:] if g is not None), "")
            if OLD in val:
                keys.add(m.group(1))
                n += val.count(OLD)
        assert "TrapNoteJ" not in src, name                 # 文の表は、TrapNote と同じまま（名前は、出すときに brand.js が変える）
    total = sum(_read("static/" + name).count(OLD) for name in ("i18n.js", "i18n_public.js", "i18n_search.js"))
    assert n == total, (n, total)                           # 表の中の「TrapNote」を、全部、鍵つきで拾えている
    return keys


def _brand_keys():
    src = _read("static/brand.js")
    m = re.search(r"const BRAND_KEYS = new Set\(\[(.*?)\]\);", src, re.S)
    assert m
    keys = re.findall(r"'([^']+)'", m.group(1))
    assert len(keys) == len(set(keys))
    return set(keys)


def test_screen_texts_are_classified():
    keys, brand_keys = _screen_keys(), _brand_keys()
    assert not (brand_keys & KEEP_KEYS)
    assert keys - brand_keys - KEEP_KEYS == set(), "「TrapNote」がどちらの意味かを、まだ決めていない鍵（tests/test_trapnotej.py の先頭を見る）"
    assert brand_keys - keys == set() and KEEP_KEYS - keys == set()        # 使っていない鍵が、一覧に残っていない


def test_no_other_app_name_written_in_the_pages():
    """画面の台本（文の表と brand.js のほか）と HTML に、じかに書いてある「TrapNote」は、窓の題だけ（brand.js が、出すときに変える）。注記の行は数えない"""
    found = []
    for path in sorted(glob.glob(os.path.join(ROOT, "static", "*.js")) + glob.glob(os.path.join(ROOT, "static", "*.html"))):
        name = os.path.basename(path)
        if name.startswith("i18n") or name == "brand.js":
            continue
        for line in io.open(path, encoding="utf-8"):
            s = line.strip()
            if OLD in s and not s.startswith(("//", "/*", "*")):
                found.append((name, s))
    titles = [x for x in found if x[1] == "<title>TrapNote</title>" or "document.title = `TrapNote — ${t('adv_title')}`" in x[1]]
    assert found == titles, [x for x in found if x not in titles]
    assert sorted(set(x[0] for x in titles)) == ["index.html", "search.html", "search.js"]
    for page, before in (("index.html", "/static/app.js"), ("search.html", "/static/search.js")):
        src = _read("static/" + page)
        assert src.index("/static/i18n.js") < src.index("/static/brand.js") < src.index(before), page       # brand.js は、文の表のあと、画面の台本の前


def test_documents_and_installers():
    """日本語が先: README.md が日本語（英語は README.en.md）。インストーラと Mac の台本は、日本語から始まる"""
    assert _read("README.md").split("\n")[0] == "日本語 | [English](README.en.md)"
    assert _read("README.en.md").split("\n")[0] == "[日本語](README.md) | English"
    assert _read("docs/manual.ja.md").split("\n")[0] == "日本語 | [English](manual.md)"
    assert _read("docs/manual.md").split("\n")[0] == "[日本語](manual.ja.md) | English"
    assert not os.path.exists(os.path.join(ROOT, "README.ja.md"))          # TrapNote の README.ja.md は、ここでは README.md
    assert os.path.isfile(os.path.join(ROOT, "docs", "trapnotej.md"))
    cs = _read("installer/TrapNoteSetup.cs")
    assert "public static bool Ja = true;" in cs and '@"C:\\TrapNoteJ"' in cs
    assert '@"C:\\trapnote\\' not in cs                                    # TrapNote のフォルダの中の Python の環境は、借りない
    mac = _read("install-mac.command")
    assert "\nJA=1\n" in mac and 'LAUNCH="$HOME/Desktop/TrapNoteJ.command"' in mac


def test_version_list_has_the_current_version():
    """docs/trapnotej.md の「版の一覧」に、いまの版の行がある（版の番号を変えたら、1 行足す）"""
    import trapnote

    doc = _read("docs/trapnotej.md")
    table = doc.split("\n## 版の一覧\n", 1)[1].split("\n## ", 1)[0]
    assert "\n| v%s | " % trapnote.VERSION in table
