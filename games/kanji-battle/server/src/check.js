// 送られてきた記録の検査。形がおかしいものは DB に入れない
export const MAX_CHAR = 400_000, MAX_INK = 1_500_000;   // バイト
export const ID_RE = /^[23456789ABCDEFGHJKMNPQRSTUVWXYZ]{6}$/;
const OP_RE = /^[\w-]{8,40}$/, INK_RE = /^[\w.-]{0,1000}$/;
const BAD_KEY = new Set(['__proto__', 'constructor', 'prototype']);
const isObj = v => !!v && typeof v === 'object' && !Array.isArray(v);
export const isInt = (v, a, b) => Number.isInteger(v) && v >= a && v <= b;

/* タグになりうる「<」、深すぎる入れ子、あぶない名前のキーを断る */
function clean(v, depth = 0) {
  if (depth > 12) return false;
  if (typeof v === 'string') return !v.includes('<');
  if (typeof v !== 'object' || v === null) return true;
  if (Array.isArray(v)) return v.every(x => clean(x, depth + 1));
  return Object.keys(v).every(k => !BAD_KEY.has(k) && !k.includes('<') && clean(v[k], depth + 1));
}

export function checkSave(b) {
  if (!isObj(b) || !isObj(b.data)) return 'body';
  if (!isInt(b.base, 0, 1e9)) return 'base';
  if (typeof b.op !== 'string' || !OP_RE.test(b.op)) return 'op';
  if (b.tried !== undefined && !(Array.isArray(b.tried) && b.tried.length <= 50 && b.tried.every(x => typeof x === 'string' && OP_RE.test(x)))) return 'tried';
  if (!isInt(b.fmt, 1, 1000)) return 'fmt';
  if (!isInt(b.wrote, 0, 10000)) return 'wrote';
  if (b.origin != null && !(typeof b.origin === 'string' && ID_RE.test(b.origin))) return 'origin';
  const { name, ...d } = b.data;
  if (typeof name !== 'string' || !name || name.length > 6) return 'name';   // 名前は、画面に出すときにゲームが無害にする
  if (!isInt(d.color, 0, 7)) return 'color';
  if (!isInt(d.rank, 1, 12)) return 'rank';
  if (d.layer !== undefined && !isInt(d.layer, 0, 100)) return 'layer';
  if (!isObj(d.m) || !Object.values(d.m).every(isObj)) return 'm';
  if (d.dig !== undefined && !isObj(d.dig)) return 'dig';
  if (!clean(d)) return 'content';
  return null;
}

const inkMap = v => v === undefined || (isObj(v) && Object.keys(v).every(k => [...k].length === 1 && typeof v[k] === 'string' && INK_RE.test(v[k])));
export function checkInk(o) {
  if (!isObj(o)) return 'body';
  if (o.n !== undefined && !isInt(o.n, 0, 1e9)) return 'n';
  if (o.r !== undefined && !(typeof o.r === 'string' && [...o.r].length === 1)) return 'r';
  if (!inkMap(o.f) || !inkMap(o.l) || !inkMap(o.w)) return 'map';
  if (o.x !== undefined && !(Array.isArray(o.x) && o.x.length <= 300 && o.x.every(e => Array.isArray(e) && e.length === 2 && typeof e[0] === 'string' && [...e[0]].length === 1 && typeof e[1] === 'string' && INK_RE.test(e[1])))) return 'x';
  return null;
}

/* 筆跡は足し合わせる。端末の容量不足で消えた字があっても、サーバーの字は残る。
   f（最初の字）は先にあった方、l（最後の字）と w（壁の字）は新しく来た方。x は重なりを除いて新しい300個 */
export function mergeInk(old, add) {
  const seen = new Set(), x = [];
  for (const e of [...(old.x || []), ...(add.x || [])]) { const k = e[0] + e[1]; if (!seen.has(k)) { seen.add(k); x.push(e); } }
  const o = { n: Math.max(old.n || 0, add.n || 0), f: { ...add.f, ...old.f }, l: { ...old.l, ...add.l }, x: x.slice(-300), w: { ...old.w, ...add.w } };
  const r = add.r || old.r; if (r) o.r = r;
  return o;
}
