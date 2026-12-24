# TrapNoteJ と TrapNote の違い

TrapNoteJ は、[TrapNote](https://github.com/YoshihiroNakashima/trapnote) の日本語版です。機能は TrapNote と同じで、画面、インストーラ、文書が、日本語から始まります。
TrapNoteJ の版と、それぞれがもとにした TrapNote の版は、下の「[版の一覧](#版の一覧)」にあります。

- 日本語で使う人は、TrapNoteJ を使ってください。
- 英語から始まる画面がよい人は、TrapNote を使ってください（TrapNoteJ も、画面の「EN」で英語にできます）。

## 同じもの

- 機能、画面の作り、判定の規則、使う AI のモデル。
- プロジェクトの形。結果は、どちらでも、動画のフォルダの中の `TrapNote` フォルダに入ります（フォルダの名前は、TrapNoteJ でも `TrapNote` です）。
  TrapNote で作ったプロジェクトは TrapNoteJ でそのまま開けます。逆もできます。
- 書き出すファイルの形（CSV、Camtrap DP、Timelapse2 など）。
- Python の環境の名前（`trapnote`）と、その中身。

## 違うもの

| 項目 | TrapNote | TrapNoteJ |
|---|---|---|
| アプリの名前（窓の題、デスクトップのアイコン、インストーラ） | TrapNote | TrapNoteJ |
| はじめの画面の言語 | パソコンの表示の言語（日本語のパソコンでは日本語、それ以外では英語） | いつも日本語（右上の「EN」で英語にできます） |
| インストーラと、macOS 用の台本の言語 | パソコンの表示の言語 | いつも日本語 |
| 入れる先の既定のフォルダ（Windows） | `C:\TrapNote` | `C:\TrapNoteJ` |
| 既定のポート | 8765 | 8775 |
| README | `README.md` が英語、`README.ja.md` が日本語 | `README.md` が日本語、`README.en.md` が英語 |
| 論文の事例の資料（`worked_example/`） | あります | ありません（[TrapNote のリポジトリ](https://github.com/YoshihiroNakashima/trapnote/tree/main/worked_example) を見てください） |
| 書き出したファイルに記録されるアプリの名前（Camtrap DP の `sources`、検出の結果の JSON の `info`、解析のやり直し用のスクリプトの先頭） | TrapNote | TrapNoteJ |

ポートが違うので、同じ PC で、TrapNote と TrapNoteJ を同時に動かせます。
今後、TrapNoteJ だけの機能を足すことがあります。足したときは、この表に書きます。

## TrapNote を使っている PC に入れる

[取扱説明書の 2.5](manual.ja.md#25-新しい版にする消す) の「TrapNote から替える」を見てください。

TrapNote を入れたフォルダとは別のフォルダに入れたとき、TrapNoteJ のインストーラは、TrapNote のフォルダの中の Python の環境を使いません（TrapNoteJ のフォルダの中に、もう一度作ります）。
TrapNote のフォルダを消しても、TrapNoteJ がそのまま動くようにするためです。

## 版の一覧

| TrapNoteJ の版 | 日付 | もとにした TrapNote の版 | 内容 |
|---|---|---|---|
| v0.4.2 | 2026年12月3日 | v0.4.2 | はじめの版です。機能は、TrapNote v0.4.2 と同じです |
| v0.5.0 | 2026年12月19日 | v0.5.0 | 有効範囲の手描きと、滞在時間の手動計測（REST モデル用）を足しました。CSV の末尾に滞在時間の 5 列が付き、書き出すファイルの名前に調査回が付きます。使っていて見つかった点（再生の棒、種の登録、一覧の選択、表示する拡張子、書き出しの個体数、「＋ 項目」の窓）を直しました。自動判定と追加学習は、既定で CPU のコアを少し空けます。既定の種のリストで、「鳥類（種不明）」を使うようにしました |
| v0.5.1 | 2026年12月24日 | v0.5.1 | 「CSV を読む」で、個体数と追加項目の列も読めるようにしました（窓の「項目の列（個体数、追加項目）」の表で、項目ごとに CSV の列を選びます）。「取り込む内容」で「項目だけ」を選ぶと、種と確認の状態は変えずに、確認済みの動画にも項目の値を入れます。1 つ前の動画の記録を写せるようにしました（「前の記録を写す」のボタンと C キー）。固定の項目に「視界不良」を足しました。フォルダの木と「地点」の欄が、そろって動くようにしました。絞り込みの欄を選んだあとでも、← → と Enter が使えるようにしました。Mac で、フォルダを選ぶ窓が前に出るようにしました（実際の Mac では、まだ確かめていません）。小さい画面でも使いやすいように、画面の配置を直しました: 上のバーはいつも 1 段で、幅に入りきらないボタンは「その他 ▾」に入ります。高さの低い窓では、再生の操作も 1 段になり（入りきらないものは歯車の中）、絞り込みの欄は帯「絞り込みと並べ方」で畳めます。「確定して次へ」と、窓の下のボタンは、いつも見えています（Windows の Edge と Chrome、実際の小さい画面の PC では、まだ確かめていません） |

はじめの版の番号は、もとにした TrapNote の番号に合わせました。このあとの番号は、TrapNote とは別に進みます。
配布ファイルは、[Releases のページ](https://github.com/YoshihiroNakashima/TrapNoteJ/releases) にあります。

## 開発する人へ

### リポジトリの成り立ち

TrapNoteJ の `main` は、TrapNote の `main`（v0.4.2 = コミット `fde5c1e`）の上に、TrapNoteJ の変更を重ねたものです。TrapNote の履歴を、そのまま持っています。
TrapNote のタグは、持っていません。このリポジトリのタグ（`v0.4.2` など）は、どれも TrapNoteJ の版です（上の「版の一覧」）。

### TrapNoteJ だけの部分

TrapNote の変更を取り込みやすいように、TrapNoteJ だけの部分は、少ない場所にまとめてあります。

| 場所 | 内容 |
|---|---|
| `trapnote/__init__.py` | `APP_NAME = "TrapNoteJ"`。`APP_ID`（`trapnote`）は変えていません |
| `trapnote/config.py` | 既定のポート（8775）。`system_language()` が、いつも `ja` を返します（環境変数 `TRAPNOTE_LANG` があれば、それを使います） |
| `trapnote/brand.py`、`trapnote/lang.py` | サーバーが出す文の中のアプリの名前を、出すときに TrapNoteJ にします（下の「文の中の名前」） |
| `static/brand.js`、`static/index.html`、`static/search.html`、`static/dialogs.js`（1 行） | 画面の文の中のアプリの名前を、出すときに TrapNoteJ にします |
| `trapnote/camtrapdp.py`、`trapnote/detect.py` | 書き出すファイルに記録するアプリの名前に、`APP_NAME` を使います |
| `app.py` | `--port` の説明の番号 |
| `installer/`、`install-mac.command`、`start-mac.command`、`インストール.bat` | 名前、既定のフォルダ、言語（日本語が先。英語にするには、インストーラは `/lang=en`、台本は `TRAPNOTE_LANG=en`）、配布ファイルの名前（`TrapNoteJ-Setup-….exe`、`TrapNoteJ-…-macOS-apple-silicon.zip`）、インストーラが探す conda の場所 |
| `.github/workflows/` | 配布ファイルとフォルダの名前。`release.yml`（配布ファイルを作って、リリースの下書きに添える）は、説明の作り方が違います（TrapNoteJ は、この文書の「版の一覧」の行から作ります） |
| `tests/test_trapnotej.py`、`tests/test_language.py`、`tests/test_mac_package.py`、`tests/e2e/run_e2e.py` | TrapNoteJ の決まりの試験 |
| `README.md`、`README.en.md`、`docs/manual.ja.md`、`docs/manual.md`、`docs/trapnotej.md`、`docs/images/` の図の題 | 文書 |

`docs/technical-notes.md` と `確認事項.md` は、TrapNote のものを、そのまま置いています。

### 文の中の名前

プログラムの文には「TrapNote」と書いてあります。この「TrapNote」には、2 つの意味があります。

- **アプリの名前**（「TrapNote は終了しました」など）。TrapNoteJ では「TrapNoteJ」と出します。
- **プロジェクトの形**（「TrapNote フォルダ」、「TrapNote のプロジェクト」など）。TrapNoteJ でも、そのまま出します。

文そのものは、TrapNote と同じにしてあります（書き換えると、TrapNote の変更を取り込むたびに食い違うためです）。
アプリの名前の意味で「TrapNote」と言っている文を、`trapnote/brand.py`（サーバーの文）と `static/brand.js`（画面の文）に並べてあり、出すときに、名前だけを置き換えます。

TrapNote から新しい文を取り込んで、その文に「TrapNote」が入っていると、`tests/test_trapnotej.py` が落ちます。
どちらの意味かを決めて、アプリの名前なら `brand.py` か `brand.js` の一覧に、プロジェクトの形なら試験の側の一覧に足します。

### 変更の入れ方

- **TrapNote と TrapNoteJ の両方に入れる変更**: TrapNote で作って、TrapNoteJ に取り込みます（TrapNote のリポジトリをリモート `trapnote` として登録しておき、`git cherry-pick -x <コミット>`）。
  README は、ファイルの名前が入れ替わっています（TrapNote の `README.ja.md` = TrapNoteJ の `README.md`、TrapNote の `README.md` = TrapNoteJ の `README.en.md`）。
  文書の中のアプリの名前は、TrapNoteJ に直します。取り込んだあと、`python -m pytest tests` を流します。
- **TrapNoteJ だけの変更**: TrapNoteJ にだけ入れます。できるだけ、新しいファイルに置きます（TrapNote と同じファイルを変える所を、少なくするためです）。この文書の「違うもの」の表に書きます。
- **新しい版を出すとき**: 版の番号を変えたら、この文書の「版の一覧」に 1 行足します（いまの版の行がないと、`tests/test_trapnotej.py` が落ちます）。
  版は、GitHub の画面だけで出せます（git でタグを push しなくてよい）。
  Actions のページで「release (draft)」を選び、「Run workflow」にタグ（`v0.5.0` など）を入れて流します（`.github/workflows/release.yml`）。
  Windows 用のインストーラと macOS 用の配布ファイルを作り、リリースの下書きに添えます（インストーラは、その場で 1 回入れて確かめます）。
  もとにするソースコードは、そのタグがもうあればタグ、まだなければ `main` の先頭です（プログラムの版の番号がタグと合わないと、止まります）。
  下書きは、利用者には見えません。[Releases のページ](https://github.com/YoshihiroNakashima/TrapNoteJ/releases) で、説明（「この版」と「確かめたこと」）を確かめてから、「Publish release」で公開します。
  タグがまだなかったときは、公開したときに、もとにしたコミットにタグができます。
  タグができると（公開しても、push しても）、GitHub Actions の「install and run」と「macOS package」が、そのタグで、説明書きのとおりに入れて、本物のモデルで最後まで動かします。
  公開の前に確かめたいときは、Actions のページで、この 2 つを `main` で流します（「Run workflow」）。
  README の入れ方の説明は、公開した最新のリリース（`releases/latest`）を指しています。
