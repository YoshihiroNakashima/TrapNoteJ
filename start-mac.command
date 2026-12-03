#!/bin/sh
# TrapNoteJ を Mac で起動する。Finder でこのファイル（か、デスクトップの TrapNoteJ.command）をダブルクリックする。
# install-mac.command が作った conda 環境 trapnote の Python で、このフォルダの app.py を動かす。引数は、そのまま app.py に渡す
# （例: start-mac.command --edition lite）。ターミナルの窓は、TrapNoteJ が動いている間、開いたままになる（画面の「終了」で閉じられるようになる）。
# 書き方: POSIX の sh の範囲。改行は LF。

DIR=$(cd "$(dirname "$0")" && pwd)
PY=""
if [ -f "$DIR/.trapnote-python" ]; then PY=$(cat "$DIR/.trapnote-python"); fi          # install-mac.command が書いた Python の場所
if [ -z "$PY" ] || [ ! -x "$PY" ]; then
  PY=""
  for p in "$DIR/miniforge3/envs/trapnote/bin/python" "$HOME/miniforge3/envs/trapnote/bin/python" "$HOME/miniconda3/envs/trapnote/bin/python" \
           "$HOME/anaconda3/envs/trapnote/bin/python" "$HOME/mambaforge/envs/trapnote/bin/python" "$HOME/.conda/envs/trapnote/bin/python" \
           /opt/homebrew/Caskroom/miniforge/base/envs/trapnote/bin/python /opt/miniconda3/envs/trapnote/bin/python /opt/anaconda3/envs/trapnote/bin/python; do
    if [ -x "$p" ]; then PY="$p"; break; fi
  done
fi
if [ -z "$PY" ]; then
  case "${TRAPNOTE_LANG:-}" in          # TrapNoteJ は、日本語を先に出す。英語にするには、TRAPNOTE_LANG=en
    en*|EN*) printf '%s\n' 'The Python of the conda environment trapnote was not found. Run install-mac.command first, or see the README.' ;;
    *) printf '%s\n' 'conda 環境 trapnote の Python が見つかりません。先に install-mac.command を実行するか、README を見てください。' ;;
  esac
  exit 1
fi
cd "$DIR" || exit 1
exec "$PY" app.py "$@"
