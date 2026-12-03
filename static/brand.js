'use strict';
/* TrapNoteJ: 画面の文の中の、アプリの名前。i18n.js（と i18n_public.js、i18n_search.js）のあとに読み込む。

   TrapNoteJ のプログラムは TrapNote と同じもので、文の表（i18n*.js）には「TrapNote」と書いてある。その「TrapNote」には 2 つの意味がある:
     ・アプリの名前（「TrapNote は終了しました」など）              → TrapNoteJ と出す
     ・プロジェクトの形（「TrapNote フォルダ」、「TrapNote のプロジェクト」） → そのまま出す（形は TrapNote と同じで、どちらのアプリでも開ける）
   文の表を書き換えると、TrapNote の変更を取り込むたびに食い違う。そこで、アプリの名前の意味で「TrapNote」と言っている文の鍵を
   ここに並べておき、t() が返すときに、名前だけを置き換える。サーバーが出す文は、trapnote/brand.py が同じことをする。

   決まり（tests/test_trapnotej.py が見ている）: 文の表で「TrapNote」を含む鍵は、下の BRAND_KEYS（アプリの名前）か、
   試験の側の一覧（プロジェクトの形）の、どちらかに入れる。TrapNote から新しい文を取り込んだときは、どちらの意味かを決めて、足す。 */
const BRAND_NAME = 'TrapNoteJ';
const BRAND_KEYS = new Set([
  'ed_name_public', 'ed_name_lite', 'ed_name_research', 'ed_tip_lite', 'ed_busy_msg',
  'bye', 'adv_quit', 'ex_script_cmd', 'dt_no_cuda', 'dt_no_dill',
  'timelapse_tip', 'tl_step2_help', 'tl_map_help', 'tl_role_skip',
  'vx_mode_project', 'origin_tip',
]);
const BRAND_RE = /TrapNote(?!J)/g;
const tBrand = t;
t = function (key, ...rest) {
  const s = tBrand(key, ...rest);
  return (typeof s === 'string' && BRAND_KEYS.has(key)) ? s.replace(BRAND_RE, BRAND_NAME) : s;
};
// 窓の題（<title>TrapNote</title> と、台本が付ける「TrapNote — …」）
(function () {
  const fix = () => { const s = document.title.replace(BRAND_RE, BRAND_NAME); if (s !== document.title) document.title = s; };
  fix();
  const el = document.querySelector('title');
  if (el && typeof MutationObserver !== 'undefined') new MutationObserver(fix).observe(el, { childList: true, characterData: true, subtree: true });
})();
