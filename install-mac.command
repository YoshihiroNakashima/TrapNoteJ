#!/bin/sh
# TrapNote を Mac（Apple シリコン）に入れる。Finder でこのファイルをダブルクリックするか、ターミナルで sh install-mac.command。
#
# すること（Windows のインストーラ installer/TrapNoteSetup.cs と同じ手順）:
#   1. conda を探す。使うのは、前にこの台本が入れた <このフォルダ>/miniforge3 か、環境 trapnote がもうある conda だけ。
#      どちらもなければ、Miniforge（conda-forge が配っている conda）を取ってきて <このフォルダ>/miniforge3 に入れる
#      （シェルの設定ファイルには書かない）。環境のない Anaconda などに新しく作らないのは、Mac ごとに conda の版や設定が違うため
#   2. conda 環境 trapnote を作る。env/trapnote-env.yml を読んで、conda で Python を入れ（配布元は conda-forge だけ）、pip でモジュールを入れる。
#      もうあるときは、足りないモジュールだけを pip で足す（入っていて条件に合うものの版は変えない）。
#      conda env create -f を使わないのは、pip の部分の出力が終わるまで出ないので止まって見えること、利用者の .condarc の配布元が混ざることのため
#   3. MegaDetector を依存なしで入れる
#   4. デスクトップに、起動用の TrapNote.command を作る
# 記録は <このフォルダ>/install.log に残る。途中で止まったら、もう一度実行すれば、入ったところの続きから始まる。
#
# 引数（試験と、ターミナルから入れるとき用）:
#   --own-conda    もとからある環境 trapnote を使わず、<このフォルダ>/miniforge3 に作る
#   --no-shortcut  デスクトップに TrapNote.command を作らない
#   --dry-run      何も入れない。流すはずの命令を出すだけ
# 書き方: macOS の /bin/sh（古い bash）でも動くように、POSIX の sh の範囲で書く。改行は LF（.gitattributes で決めてある）。

DIR=$(cd "$(dirname "$0")" && pwd)
LOG="$DIR/install.log"
YML="$DIR/env/trapnote-env.yml"
REQ="$DIR/install-requirements.txt"
ENV_NAME=trapnote
MINIFORGE_URL="https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-MacOSX-arm64.sh"
MEGADETECTOR="megadetector==10.0.28"
OWN_ONLY=0
SHORTCUT=1
DRY=0
for a in "$@"; do
  case "$a" in
    --own-conda) OWN_ONLY=1 ;;
    --no-shortcut) SHORTCUT=0 ;;
    --dry-run) DRY=1 ;;
  esac
done

# 文の言語（日本語の Mac では日本語、ほかは英語）
JA=0
case "${LC_ALL:-}${LANG:-}" in ja*) JA=1 ;; esac
if [ "$JA" = 0 ] && command -v defaults >/dev/null 2>&1; then
  case "$(defaults read -g AppleLanguages 2>/dev/null | sed -n '2p')" in *ja*) JA=1 ;; esac
fi
t() { if [ "$JA" = 1 ]; then printf '%s\n' "$1"; else printf '%s\n' "$2"; fi; }
step() { printf '\n=== %s ===\n' "$(t "$1" "$2")"; }
fail() {
  printf '\n%s %s\n' "$(t '失敗しました:' 'FAILED:')" "$1"
  t "記録: $LOG" "log: $LOG"
  return 1
}
# 命令を 1 つ流す（--dry-run のときは、出すだけ）
run() {
  if [ "$DRY" = 1 ]; then printf '[dryrun] %s\n' "$*"; return 0; fi
  printf '> %s\n' "$*"
  "$@"
}
has_env() { "$1" env list 2>/dev/null | awk '{print $1}' | grep -qx "$ENV_NAME"; }

main() {
  printf '\n######## TrapNote install-mac %s ########\n' "$(date '+%Y-%m-%d %H:%M:%S')"
  if [ -f "$DIR/VERSION.txt" ]; then printf 'version: %s\n' "$(cat "$DIR/VERSION.txt")"; fi
  FLAGS=""
  if [ "$DRY" = 1 ]; then FLAGS="$FLAGS  [dryrun]"; fi
  if [ "$OWN_ONLY" = 1 ]; then FLAGS="$FLAGS  [own-conda]"; fi
  if [ "$SHORTCUT" = 0 ]; then FLAGS="$FLAGS  [no-shortcut]"; fi
  printf 'folder: %s%s\n' "$DIR" "$FLAGS"

  # ---- この Mac で使えるか
  if [ -z "${TRAPNOTE_FAKE_MAC:-}" ]; then          # TRAPNOTE_FAKE_MAC は試験用（Mac でない計算機で、流れだけを確かめる）
    if [ "$(uname -s)" != Darwin ]; then
      fail "$(t 'この台本は macOS 用です。Windows はインストーラ、Linux は README の手順を使ってください。' 'This script is for macOS. Use the installer on Windows and the README steps on Linux.')"; return 1
    fi
    if [ "$(sysctl -n hw.optional.arm64 2>/dev/null)" != 1 ]; then
      fail "$(t 'Apple シリコン（M1 以降）の Mac が要ります。Intel の Mac では、いまの PyTorch が配られていないので使えません。' 'A Mac with Apple silicon (M1 or later) is needed. Intel Macs are not supported, because current versions of PyTorch are not distributed for them.')"; return 1
    fi
  fi
  if [ ! -f "$DIR/app.py" ] || [ ! -f "$YML" ]; then
    fail "$(t 'このファイルは、TrapNote のフォルダ（app.py のある所）の中に置いたまま実行してください。' 'Run this file from inside the TrapNote folder (the one that holds app.py).')"; return 1
  fi
  case "$DIR" in
    *[!A-Za-z0-9_./-]*)
      fail "$(t "フォルダの場所に、空白や日本語などが入っています（$DIR）。conda が動かないことがあるので、TrapNote のフォルダを、半角の英数字だけの場所（例: ホームフォルダの直下）に移してから、もう一度実行してください。" "The path of this folder contains spaces or non-ASCII characters ($DIR). conda can fail there. Move the TrapNote folder to a place whose path has only ASCII letters and digits (for example, directly in your home folder) and run this file again.")"; return 1 ;;
  esac
  # env/trapnote-env.yml から、conda で入れるもの（python=3.11、pip）と、pip で入れるもの（install-requirements.txt に書く）を読む。
  # この yml の形（dependencies の並びと、その中の「- pip:」の並び）だけを相手にする、簡単な読み方
  CONDA_DEPS=$(awk '
    /^dependencies:/ { dep = 1; next }
    dep && /^  - pip:/ { exit }
    dep && /^  - / { line = $0; sub(/^  - /, "", line); sub(/[ \t]*#.*$/, "", line); if (line != "") printf "%s ", line }
  ' "$YML")
  PIP_DEPS=$(awk '
    /^  - pip:/ { pip = 1; next }
    pip && /^      - / { line = $0; sub(/^      - /, "", line); sub(/[ \t]+#.*$/, "", line); if (line != "") print line }
  ' "$YML")
  if [ -z "$CONDA_DEPS" ] || [ -z "$PIP_DEPS" ]; then
    fail "$(t 'env/trapnote-env.yml から、要るモジュールの一覧を読めませんでした。' 'Could not read the module list from env/trapnote-env.yml.')"; return 1
  fi
  # ダウンロードしたファイルに付く「隔離」の印を、このフォルダから外す（起動用のファイルを開くたびに止められないように）
  if command -v xattr >/dev/null 2>&1 && [ "$DRY" = 0 ]; then xattr -dr com.apple.quarantine "$DIR" 2>/dev/null; fi

  step '1/4 conda を探す' '1/4 Looking for conda'
  OWN="$DIR/miniforge3"
  CONDA=""
  EXISTS=0
  if [ -x "$OWN/bin/conda" ]; then
    CONDA="$OWN/bin/conda"
    if has_env "$CONDA"; then EXISTS=1; fi
    printf '  [use] %s\n' "$OWN"
  elif [ "$OWN_ONLY" = 0 ]; then
    for c in "$(command -v conda 2>/dev/null)" "$HOME/miniforge3/bin/conda" "$HOME/miniconda3/bin/conda" "$HOME/anaconda3/bin/conda" \
             "$HOME/mambaforge/bin/conda" /opt/homebrew/Caskroom/miniforge/base/bin/conda /opt/miniconda3/bin/conda /opt/anaconda3/bin/conda; do
      if [ -z "$c" ] || [ ! -x "$c" ]; then continue; fi
      if has_env "$c"; then
        CONDA="$c"; EXISTS=1
        printf '  [use] %s  (env %s exists)\n' "$c" "$ENV_NAME"
        break
      fi
      printf '  [skip] %s  (a conda without the env %s: not used)\n' "$c" "$ENV_NAME"
    done
  fi
  if [ -z "$CONDA" ]; then
    FREE_KB=$(df -k "$DIR" 2>/dev/null | awk 'NR==2 {print $4}')
    case "$FREE_KB" in
      ''|*[!0-9]*) ;;
      *)
        printf '%s %s GB\n' "$(t 'ディスクの空き:' 'free disk space:')" "$((FREE_KB / 1048576))"
        if [ "$DRY" = 0 ] && [ "$FREE_KB" -lt 6291456 ]; then
          fail "$(t 'ディスクの空きが足りません（新しく入れるには 6 GB ほど要ります）。' 'Not enough free disk space (about 6 GB is needed for a new installation).')"; return 1
        fi ;;
    esac
    t '専用の Miniforge を入れます（シェルの設定ファイルには書きません）。' 'Installing a private Miniforge (your shell configuration files are not changed).'
    TMPSH="${TMPDIR:-/tmp}/Miniforge3-MacOSX-arm64.$$.sh"
    run curl -fL --retry 3 --retry-delay 2 -o "$TMPSH" "$MINIFORGE_URL" || {
      fail "$(t 'Miniforge を取ってこられませんでした（ネットワークを確かめて、もう一度実行してください）。' 'The Miniforge download failed (check the network and run this file again).')"; return 1; }
    run bash "$TMPSH" -b -u -p "$OWN" || { fail "$(t 'Miniforge を入れられませんでした。' 'Miniforge was not installed.')"; return 1; }
    rm -f "$TMPSH"
    CONDA="$OWN/bin/conda"
  fi
  printf 'conda: %s\n' "$CONDA"

  step '2/4 Python の環境（trapnote）を作る。10 分ほどかかります' '2/4 Creating the Python environment (trapnote). This takes about 10 minutes'
  if [ "$DRY" = 1 ]; then
    printf '[dryrun] write %s\n' "$REQ"
    printf '%s\n' "$PIP_DEPS" | sed 's/^/    /'
  else
    printf '%s\n' "$PIP_DEPS" > "$REQ"
  fi
  if [ "$EXISTS" = 1 ]; then
    t '環境 trapnote があるので、足りないモジュールだけを足します（入っているものの版は変えません）。' 'The environment trapnote exists. Adding only the missing modules (installed versions are kept).'
  else
    t '環境 trapnote を作ります（まず Python。1〜2 分）。' 'Creating the environment trapnote (Python first; 1-2 minutes).'
    # 配布元は conda-forge だけにする（--override-channels。利用者の .condarc の配布元を混ぜない）。$CONDA_DEPS は、空白で分けて渡す
    # shellcheck disable=SC2086
    run "$CONDA" create -y -n "$ENV_NAME" --override-channels -c conda-forge $CONDA_DEPS || {
      fail "$(t '環境を作れませんでした（ネットワークを確かめて、もう一度実行してください）。' 'Could not create the environment (check the network and run this file again).')"; return 1; }
  fi
  if [ "$DRY" = 1 ]; then
    ENVPY="<env>/bin/python"
  else
    ENVPY=$("$CONDA" run -n "$ENV_NAME" python -c 'import sys; print(sys.executable)' 2>/dev/null | tail -n 1)
    if [ -z "$ENVPY" ] || [ ! -x "$ENVPY" ]; then
      fail "$(t '環境 trapnote の Python が見つかりません。' 'The Python of the environment trapnote was not found.')"; return 1
    fi
  fi
  printf 'python: %s\n' "$ENVPY"
  t 'モジュールを入れます。PyTorch などを取ってくるので、数分かかります。' 'Installing the modules. PyTorch and other packages are downloaded; this takes a few minutes.'
  # --no-cache-dir: 取ってきたファイルの控えを、利用者のフォルダに残さない
  run "$ENVPY" -m pip install --no-cache-dir --disable-pip-version-check -r "$REQ" || {
    fail "$(t 'モジュールを入れられませんでした（ネットワークを確かめて、もう一度実行してください。入ったところの続きから始まります）。' 'Could not install the modules (check the network and run this file again; it continues from where it stopped).')"; return 1; }

  step '3/4 MegaDetector を入れる' '3/4 Installing MegaDetector'
  # megadetector 本体は、依存の衝突（ultralytics-yolov5 と yolov5）を避けるため、依存なしで入れる（README、インストーラと同じ）
  run "$ENVPY" -m pip install --no-cache-dir --disable-pip-version-check --no-deps "$MEGADETECTOR" || {
    fail "$(t 'MegaDetector を入れられませんでした（ネットワークを確かめてください）。' 'Could not install MegaDetector (check the network).')"; return 1; }
  if [ "$DRY" = 0 ]; then
    "$ENVPY" -c "import torch; m = getattr(torch.backends, 'mps', None); print('torch', torch.__version__, 'MPS', bool(m and m.is_available()))" || {
      fail "$(t 'PyTorch を読み込めません。' 'PyTorch does not load.')"; return 1; }
    printf '%s\n' "$ENVPY" > "$DIR/.trapnote-python"          # 起動用のファイル（start-mac.command）が読む
  fi

  step '4/4 デスクトップに起動用のファイルを作る' '4/4 Creating the launcher on the desktop'
  LAUNCH="$HOME/Desktop/TrapNote.command"
  if [ "$SHORTCUT" = 0 ]; then
    t '（作りません）' '(no launcher)'
  elif [ "$DRY" = 1 ]; then
    printf '[dryrun] write %s\n' "$LAUNCH"
  elif [ -d "$HOME/Desktop" ]; then
    { printf '#!/bin/sh\n'
      printf '# TrapNote を起動する（install-mac.command が作ったもの。消してもかまわない）\n'
      printf 'exec "%s/start-mac.command" "$@"\n' "$DIR"; } > "$LAUNCH" && chmod +x "$LAUNCH" && printf '%s\n' "$LAUNCH"
  else
    t '（デスクトップのフォルダがないので、作りません）' '(there is no Desktop folder; no launcher)'
  fi

  printf '\n'
  if [ "$SHORTCUT" = 1 ] && [ "$DRY" = 0 ] && [ -x "$LAUNCH" ]; then
    t 'できました。デスクトップの「TrapNote.command」をダブルクリックすると起動します。' 'Done. Double-click "TrapNote.command" on the desktop to start TrapNote.'
  else
    t 'できました。このフォルダの「start-mac.command」で起動します。' 'Done. Start TrapNote with "start-mac.command" in this folder.'
  fi
  return 0
}

# 出力を、画面と install.log の両方に出す（sh には pipefail がないので、終了コードはファイルで受け渡す）
ST="${TMPDIR:-/tmp}/trapnote-install.$$.status"
{ main; echo $? > "$ST"; } 2>&1 | tee -a "$LOG"
CODE=$(cat "$ST" 2>/dev/null || echo 1)
rm -f "$ST"
exit "$CODE"
