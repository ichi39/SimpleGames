/* 保存してよい記録の形。ここに書いた項目・型・文字だけを通し、ほかは全部断る。
   文字は、漢字か、決まった英数字だけ。HTML で意味を持つ < > " ' & ` は、どの項目にも入れられない。
   ゲームが保存する項目を増やしたら、ここにも足す（足し忘れは dev/check_sync_shape.py で分かる） */

/* 部品。合っていれば null、ちがえば、ちがった場所を返す */
const own = Object.hasOwn;
const is = f => (v, p) => f(v) ? null : p || '(全体)';
const int = (a, b) => is(v => Number.isInteger(v) && v >= a && v <= b);
const num = (a, b) => is(v => typeof v === 'number' && v >= a && v <= b);
const str = re => is(v => typeof v === 'string' && re.test(v));
const oneOf = (...l) => is(v => l.includes(v));
const isObj = v => !!v && typeof v === 'object' && !Array.isArray(v);
const or = (...fs) => (v, p) => fs.some(f => !f(v, p)) ? null : p;
const arr = (f, min, max) => (v, p) => {
  if (!Array.isArray(v) || v.length < min || v.length > max) return p;
  for (let i = 0; i < v.length; i++) { const e = f(v[i], p + '[]'); if (e) return e; }
  return null;
};
/* 項目名が決まっているもの。need は、なければいけない項目 */
const obj = (spec, need = []) => (v, p) => {
  if (!isObj(v)) return p || '(全体)';
  const at = k => p ? p + '.' + k : k;
  for (const k of need) if (!own(v, k)) return at(k);
  for (const k of Object.keys(v)) {
    if (!own(spec, k)) return at(/^\w{1,20}$/.test(k) ? k : '?');
    const e = spec[k](v[k], at(k)); if (e) return e;
  }
  return null;
};
/* 項目名が、漢字や番号などのもの */
const map = (re, f, max) => (v, p) => {
  if (!isObj(v)) return p;
  const ks = Object.keys(v);
  if (ks.length > max) return p;
  for (const k of ks) { if (!re.test(k)) return p + '.?'; const e = f(v[k], p + '.*'); if (e) return e; }
  return null;
};

const KANJI = /^[\u3400-\u9fff々]$/, KANJIS = /^[\u3400-\u9fff々]*$/, WORD = /^[a-z][a-z0-9]{0,11}$/, INK = /^[A-Za-z0-9_.-]*$/;
const kanji = str(KANJI), kanjis = (v, p) => typeof v === 'string' && v.length <= 4000 && KANJIS.test(v) ? null : p;
const word = str(WORD), word0 = or(word, oneOf('')), flag = or(int(0, 1), oneOf(true, false));
const small = int(-1, 999), count = int(0, 1e9), run = int(-1, 1e7), day = int(0, 1e6);
const tools = f => obj({ lamp: f, pick: f, bag: f, helm: f }), PLACES = /^(ido|iie|gak|pan|iti|kaji|kou|tou|tos)$/;

/* 名前: 文字、数字、かんたんな記号、絵文字 */
const NAME = /^[\p{L}\p{N}\p{M}\p{Extended_Pictographic}\u200d\ufe0f 　ー・〜～!！?？。、…♪☆★♡♥_.-]+$/u;
export const okName = (s, max) => typeof s === 'string' && s.length > 0 && s.length <= max && NAME.test(s);

/* 穴の地図 */
const xy = arr(int(-99, 999), 2, 2), CELL = /^-?\d{1,3},-?\d{1,3}$/;
const cave = obj({
  v: small, well: flag, W: int(1, 60), H: int(1, 200), L: int(0, 20), g: arr(str(/^[A-Za-z.~]{1,60}$/), 1, 200),
  p: xy, nd: xy, tn: xy, ct: xy,
  d: map(CELL, small, 9999), dr: map(CELL, str(/^[a-z]\d?$/), 9999),
  mk: map(PLACES, arr(num(-99, 999), 2, 2), 20), ex: map(PLACES, xy, 20),
  rd: arr(arr(small, 3, 3), 0, 99), rm: arr(arr(small, 3, 3), 0, 999), ge: arr(xy, 0, 99), lt: arr(xy, 0, 999),
  lm: arr(obj({ x: small, y: small, k: small, s: flag }), 0, 99),
  nh: flag, ri: flag, si: flag, sq: flag, ti: flag,
}, ['W', 'H', 'g', 'p']);
const TOWN = /^\d{1,2}$/, ask = oneOf('pol', 'get', 'kaku', 'room', 'find');
const dig2 = obj({
  b: map(TOWN, small, 30), g: obj({ board: flag, desk: flag, shelf: flag }), hv: map(PLACES, flag, 20),
  un: tools(small), tz: map(TOWN, flag, 30), w: or(cave, oneOf(null)), ws: map(TOWN, cave, 12),
  rq: arr(obj({ t: ask, i: small, k: word, n: small, p: count, L: small, at: xy, c: xy, ok: flag, dn: flag }), 0, 12),
  lt: or(ask, oneOf('')), lq: str(/^([a-z]{1,6}\d{0,4})?$/), hd: word0, jg: word0, jh: word0,
  lamp: small, pick: small, helm: small, bag: count, lv: small, fill: small, ar: small, bk: count, kn: small, lr: small, ns: count, tn: small,
  kr: run, rt: run, nt: flag, nd: flag, nb: flag, nk: flag, no: flag, nw: flag, lf: flag, let: flag, fresh: flag,
});

/* 日記: 出来事の種類と、その中身 */
const diary = obj({
  t: int(0, 1e14), k: oneOf('start', 'best', 'rank', 'gem', 'gear', 'tool', 'polish', 'village', 'rival', 'hori', 'tz', 'book', 'page'),
  a: obj({ id: word, t: oneOf('lamp', 'pick', 'bag', 'helm'), slot: oneOf('lamp', 'pick', 'bag', 'helm'), g: or(small, word), d: count, n: count, v: small, L: small, R: small, lv: small, rank: small, st: small, up: flag }),
  sp: oneOf('t'), m: small,
}, ['t', 'k', 'a']);

const dig = obj({
  best: count, total: count, runs: count, coin: count, vp: count, jobs: count, fr: count, ask: run, bs: count,
  examAt: run, scr: run, ld: day, rc: day, lamp: small,
  gear: tools(small), pc: tools(arr(count, 4, 4)),
  gems: map(WORD, obj({ n: count, k: count, p: count, cut: word }), 80),
  box: arr(obj({ L: small, k: kanji, n: small, rare: flag, sealed: flag }), 0, 9999),
  diary: arr(diary, 0, 300), ord: arr(word, 0, 99), hs: map(/^[A-Za-z0-9]{1,12}$/, count, 99), deco: map(WORD, flag, 40),
  seen: map(WORD, count, 300), hlp: map(/^[a-z0-9]{1,6}$/, count, 40), bk: map(TOWN, flag, 12),
  hl: obj({ L: small, r: run, s: arr(small, 0, 99), i: small }), sl: arr(small, 0, 3),
  sp: obj({ L: small, n: count, pt: small, p: num(0, 1), last: run }),
  pg: kanjis, rec: arr(kanji, 0, 20), kl: arr(kanji, 0, 40), x: dig2,
});

const RANK = int(1, 7), chara = obj({
  name: is(v => okName(v, 6)), color: int(0, 7), rank: RANK, st0: RANK, layer: int(0, 20),
  iid: str(/^[a-z0-9]{1,24}$/), kn: kanjis, sht: flag, sho: flag, mig: flag, pass: map(/^[1-7]$/, flag, 7),
  m: map(KANJI, obj({ n: count, g: count, a: count, v: small, d: day, gs: flag }, ['n']), 3000),
  gq: or(obj({ g: small, n: small, done: small }), oneOf(null)), lay: obj({ L: small, k: kanjis }), ln: obj({ L: small, g: small, to: count }),
  dig,
}, ['name', 'color', 'rank', 'm']);

const ID = /^[23456789ABCDEFGHJKMNPQRSTUVWXYZ]{6}$/, op = str(/^[\w-]{8,40}$/);
export const okId = s => typeof s === 'string' && ID.test(s);
const save = obj({
  base: count, op, tried: arr(op, 0, 50), fmt: int(1, 1000), wrote: int(0, 10000), origin: or(is(okId), oneOf(null)), data: chara,
}, ['base', 'op', 'fmt', 'wrote', 'data']);

const line = (v, p) => typeof v === 'string' && v.length <= 1000 && INK.test(v) ? null : p, lines = map(KANJI, line, 3000);
const ink = obj({ n: count, r: kanji, f: lines, l: lines, w: lines, x: arr((v, p) => Array.isArray(v) && v.length === 2 && !kanji(v[0], p) && !line(v[1], p) ? null : p, 0, 300) });

/* 合っていれば null、ちがえば、ちがった場所（例: data.dig.coin） */
export const checkSave = b => save(b, '');
export const checkInk = b => ink(b, '');
