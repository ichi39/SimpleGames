import { test, beforeEach, afterEach } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { Miniflare, convertV4MiniflareOptions } from 'miniflare';

const root = new URL('..', import.meta.url), read = p => readFileSync(new URL(p, root), 'utf8');
const ADMIN = 'ABCDE-FGHJK-MNPQR-STUVW-XYZ23-4', ORIGIN = 'https://ichi39.github.io';
let mf, db, seq = 0;

async function start(bindings = {}) {
  mf = new Miniflare(convertV4MiniflareOptions({
    modules: ['src/index.js', 'src/shape.js', 'src/ink.js'].map(p => ({ type: 'ESModule', path: p, contents: read(p) })),
    modulesRoot: '.', compatibilityDate: '2026-12-01', d1Databases: ['DB'],
    bindings: { ADMIN_KEY: ADMIN, ALLOWED_ORIGINS: ORIGIN, ALLOWED_COUNTRIES: 'JP', ...bindings },
  }));
  db = await mf.getD1Database('DB');
  for (const s of read('migrations/0001_init.sql').split(';').map(s => s.trim()).filter(Boolean)) await db.prepare(s).run();
}
beforeEach(() => start());
afterEach(() => mf.dispose());

async function call(method, path, { token, body, raw, ip = '203.0.113.1', country = 'JP', origin = ORIGIN, headers = {} } = {}) {
  const h = { 'CF-Connecting-IP': ip, ...headers };
  if (origin) h.Origin = origin;
  if (token) h.Authorization = 'Bearer ' + token;
  const r = await mf.dispatchFetch('https://sync.test/v1' + path, { method, headers: h, body: raw ?? (body && JSON.stringify(body)), cf: { country } });
  const t = await r.text();
  return { s: r.status, h: r.headers, b: t ? JSON.parse(t) : null };
}
const first = async () => (await call('POST', '/register', { body: { adminKey: ADMIN, name: 'iPad' } })).b.token;
const op = () => 'op-test-' + (++seq);
const hero = (o = {}) => ({ name: 'ホリ', color: 1, rank: 3, st0: 1, layer: 0, kn: '一二', m: { 一: { n: 1, g: 1, v: 1 } }, dig: { coin: 5 }, ...o });
const save = (token, id, base, o = {}, data = {}) => call('PUT', '/chars/' + id, { token, body: { base, op: op(), fmt: 2, wrote: 1, data: hero(data), ...o } });
const A = 'K7M4QX', B = 'ABCDEF';

test('入口: 国、よびだし元、鍵の設定', async () => {
  assert.equal((await call('POST', '/register', { country: 'US', body: { adminKey: ADMIN } })).b.error, 'country');
  assert.equal((await call('POST', '/register', { origin: 'https://evil.example', body: { adminKey: ADMIN } })).b.error, 'origin');
  assert.equal((await call('POST', '/register', { origin: null, body: { adminKey: ADMIN } })).b.error, 'origin');
  const o = await call('OPTIONS', '/chars'); assert.equal(o.s, 204); assert.equal(o.h.get('access-control-allow-origin'), ORIGIN);
  await mf.dispose(); await start({ ADMIN_KEY: '' });
  assert.equal((await call('POST', '/register', { body: { adminKey: '' } })).b.error, 'not_configured');
});

test('鍵がなければ、何も読めない・書けない', async () => {
  for (const [m, p] of [['GET', '/chars'], ['GET', '/chars/' + A], ['PUT', '/chars/' + A], ['DELETE', '/chars/' + A], ['POST', '/pair/new'], ['GET', '/devices'], ['GET', `/chars/${A}/ink`], ['GET', `/chars/${A}/history`]]) {
    assert.equal((await call(m, p)).s, 401, m + p);
    assert.equal((await call(m, p, { token: 'x'.repeat(43) })).s, 401, m + p);
  }
});

test('管理用の鍵: ちがえば断る。小文字や区切りなしでも通る。DBに鍵そのものは残らない', async () => {
  assert.equal((await call('POST', '/register', { body: { adminKey: 'nope' } })).b.error, 'admin_key');
  const r = await call('POST', '/register', { body: { adminKey: ADMIN.toLowerCase().replaceAll('-', ''), name: 'リビングの iPad' } });
  assert.equal(r.s, 200); assert.equal(r.b.name, 'リビングの iPad');
  assert.equal((await call('POST', '/register', { body: { adminKey: ADMIN, name: '<b>iPad' } })).b.field, 'name');
  assert.ok(!JSON.stringify((await db.prepare('SELECT * FROM devices').all()).results).includes(r.b.token));
});

test('管理用の鍵の総当たりを止める（ほかのIPは止めない）', async () => {
  for (let i = 0; i < 10; i++) assert.equal((await call('POST', '/register', { body: { adminKey: 'x' + i, name: 'x' } })).s, 403);
  assert.equal((await call('POST', '/register', { body: { adminKey: ADMIN } })).s, 429);
  assert.equal((await call('POST', '/register', { ip: '203.0.113.9', body: { adminKey: ADMIN, name: 'x' } })).s, 200);
});

test('つなぐ数字: 1回だけ使える。全角でもよい。QR用の値でも同じ', async () => {
  const t = await first(), p = (await call('POST', '/pair/new', { token: t })).b;
  assert.match(p.code, /^\d{8}$/);
  const wide = p.code.replace(/\d/g, c => String.fromCharCode(c.charCodeAt(0) + 0xfee0));
  const r = await call('POST', '/pair/claim', { body: { code: wide, name: 'スマホ' } });
  assert.equal(r.s, 200); assert.equal((await call('GET', '/chars', { token: r.b.token })).s, 200);
  assert.equal((await call('POST', '/pair/claim', { body: { code: p.code, name: 'スマホ' } })).b.error, 'code');
  assert.equal((await call('POST', '/pair/claim', { body: { link: p.link, name: 'スマホ' } })).b.error, 'code');
  const q = (await call('POST', '/pair/new', { token: t })).b;
  assert.equal((await call('POST', '/pair/claim', { body: { link: q.link, name: 'スマホ' } })).s, 200);
});

test('つなぐ数字: 同時に使っても1台だけ。期限切れは使えない', async () => {
  const t = await first(), p = (await call('POST', '/pair/new', { token: t })).b;
  const rs = await Promise.all([1, 2, 3, 4].map(() => call('POST', '/pair/claim', { body: { code: p.code, name: 'スマホ' } })));
  assert.equal(rs.filter(r => r.s === 200).length, 1);
  const q = (await call('POST', '/pair/new', { token: t })).b;
  await db.prepare('UPDATE pair_codes SET expires_at = ?').bind(Date.now() - 1).run();
  assert.equal((await call('POST', '/pair/claim', { body: { code: q.code, name: 'スマホ' } })).b.error, 'code');
});

test('つなぐ数字の総当たりは、IPを変えても全体で止まる', async () => {
  const t = await first(), p = (await call('POST', '/pair/new', { token: t })).b;
  let n = 0;
  for (let i = 0; i < 60; i++) if ((await call('POST', '/pair/claim', { ip: '198.51.100.' + i, body: { code: 'x', name: 'スマホ' } })).s === 403) n++;
  assert.equal(n, 50);
  assert.equal((await call('POST', '/pair/claim', { ip: '192.0.2.1', body: { code: p.code, name: 'スマホ' } })).s, 429);
  assert.equal((await call('POST', '/pair/claim', { ip: '192.0.2.1', body: { link: p.link, name: 'スマホ' } })).s, 200);
});

test('端末を外す: 自分はそのまま、ほかの端末は管理用の鍵がいる。外したら使えない', async () => {
  const t = await first(), p = (await call('POST', '/pair/new', { token: t })).b;
  const two = (await call('POST', '/pair/claim', { body: { code: p.code, name: 'スマホ' } })).b;
  await call('POST', '/pair/new', { token: two.token });
  assert.equal((await call('GET', '/devices', { token: t })).b.devices.length, 2);
  assert.equal((await call('DELETE', '/devices/' + two.deviceId, { token: t })).s, 403);
  assert.equal((await call('DELETE', '/devices/' + two.deviceId, { token: t, headers: { 'X-Admin-Key': ADMIN } })).s, 200);
  assert.equal((await call('GET', '/chars', { token: two.token })).s, 401);
  assert.equal(await db.prepare('SELECT COUNT(*) n FROM pair_codes').first('n'), 0);
  const me = (await call('GET', '/devices', { token: t })).b.devices[0].id;
  assert.equal((await call('DELETE', '/devices/' + me, { token: t })).s, 200);
});

test('保存と取り込み、一覧', async () => {
  const t = await first();
  assert.deepEqual((await save(t, A, 0)).b, { rev: 1 });
  assert.deepEqual((await save(t, A, 1, { wrote: 7 }, { dig: { coin: 9 } })).b, { rev: 2 });
  const g = (await call('GET', '/chars/' + A, { token: t })).b;
  assert.equal(g.rev, 2); assert.deepEqual(g.data, hero({ dig: { coin: 9 } }));
  assert.deepEqual((await call('GET', `/chars/${A}?rev=2`, { token: t })).b, { rev: 2, same: true });
  await save(t, B, 0, { origin: A });
  const l = (await call('GET', '/chars', { token: t })).b.chars;
  assert.equal(l.length, 2); assert.equal(l.find(c => c.id === B).origin, A);
  const c = l.find(c => c.id === A); assert.equal(c.wrote, 7); assert.equal(c.device, 'iPad'); assert.equal(c.data, undefined);
});

test('古い記録では上書きできない。同時の保存は1つだけ通る', async () => {
  const t = await first(); await save(t, A, 0); await save(t, A, 1, {}, { dig: { coin: 100 } });
  const r = await save(t, A, 1, {}, { dig: { coin: 0 } });
  assert.equal(r.s, 409); assert.deepEqual(r.b, { error: 'conflict', rev: 2 });
  assert.equal((await call('GET', '/chars/' + A, { token: t })).b.data.dig.coin, 100);
  assert.equal((await save(t, A, 0)).b.error, 'conflict');   // IDがたまたま同じ、別のキャラ
  const rs = await Promise.all([1, 2, 3, 4, 5].map(i => save(t, A, 2, {}, { dig: { coin: i } })));
  assert.equal(rs.filter(x => x.s === 200).length, 1);
  assert.equal(await db.prepare('SELECT COUNT(*) n FROM versions').first('n'), 3);
});

test('返事だけ失われても、自分の記録とぶつかったことにしない', async () => {
  const t = await first(), o1 = op(), o2 = op();
  await save(t, A, 0, { op: o1 });
  assert.deepEqual((await save(t, A, 0, { op: o1 })).b, { rev: 1 });               // 同じものを送りなおした
  assert.deepEqual((await save(t, A, 0, { op: o2, tried: [o1] })).b, { rev: 2 });  // 返事がないまま、続きを遊んだ
  await save(t, A, 2);                                                             // ほかの端末が続きを遊んだ
  assert.deepEqual((await save(t, A, 1, { op: o2 })).b, { rev: 3, stale: true });
  assert.equal((await save(t, A, 1, { tried: [o2] })).b.error, 'conflict');        // こちらも続きを遊んでいた: 本当のずれ
});

test('形のおかしい記録、大きすぎる記録、古いゲームからの保存を断る', async () => {
  const t = await first();
  const x = o => ({ dig: { x: { w: { W: 1, H: 1, g: ['G'], p: [0, 0], ...o } } } });
  const bad = [
    ['data.name', { name: 'ななもじのなまえ' }], ['data.name', { name: '<b>' }], ['data.name', { name: 'a"b' }], ['data.name', { name: '&lt;' }], ['data.name', { name: '' }],
    ['data.color', { color: 99 }], ['data.rank', { rank: '3' }], ['data.kn', { kn: '一"' }], ['data.kn', { kn: 'onerror' }],
    ['data.m.*', { m: { 一: 1 } }], ['data.m', { m: [] }], ['data.m.?', { m: { 'x" onerror=': { n: 1 } } }], ['data.m.*.n', { m: { 一: { n: '1' } } }], ['data.m.*.zz', { m: { 一: { n: 1, zz: 1 } } }],
    ['data.memo', { memo: 1 }], ['data.dig.memo', { dig: { memo: 'x' } }], ['data.dig.coin', { dig: { coin: '<img src=x onerror=alert(1)>' } }], ['data.dig.coin', { dig: { coin: -1 } }], ['data.dig.coin', { dig: { coin: 1.5 } }],
    ['data.dig.box[].k', { dig: { box: [{ L: 1, k: "'", n: 1 }] } }], ['data.dig.diary[].a.id', { dig: { diary: [{ t: 1, k: 'gem', a: { id: 'a"b' } }] } }], ['data.dig.diary[].k', { dig: { diary: [{ t: 1, k: 'zzz', a: {} }] } }],
    ['data.dig.x.w', x({ g: ['<script>'] })], ['data.dig.x.w', x({ dr: { '1,1': 'n"' } })], ['data.dig.x.w', x({ d: { __proto__x: 1 } })], ['data.constructor', { constructor: 1 }],
  ];
  for (const [f, d] of bad) { const r = await save(t, A, 0, {}, d); assert.equal(r.s, 400, f); assert.equal(r.b.field, f); }
  assert.equal((await save(t, A, 0, { memo: 1 })).b.field, 'memo');
  assert.equal((await call('PUT', '/chars/' + A, { token: t, raw: JSON.stringify({ base: 0, op: op(), fmt: 2, wrote: 1, data: hero() }).replace('"color"', '"__proto__":{"a":1},"color"') })).b.field, 'data.__proto__');
  assert.equal((await save(t, A, 0, { base: -1 })).b.field, 'base');
  assert.equal((await save(t, 'K7M4Q0', 0)).b.error, 'id');
  assert.equal((await call('PUT', '/chars/' + A, { token: t, raw: '{"base":0,"data":{"__proto__":{}' })).b.error, 'json');
  assert.equal((await save(t, A, 0, {}, { kn: 'あ'.repeat(200000) })).s, 413);
  assert.equal(await db.prepare('SELECT COUNT(*) n FROM chars').first('n'), 0);
  await save(t, A, 0, { fmt: 3 }); assert.equal((await save(t, A, 1, { fmt: 2 })).b.error, 'old_game');
});

test('けす・もどす。30日たつと本当に消える', async () => {
  const t = await first(); await save(t, A, 0); await save(t, B, 0); await call('PUT', `/chars/${A}/ink`, { token: t, body: { n: 1, f: { 一: 'AA' } } });
  assert.equal((await call('DELETE', '/chars/' + A, { token: t })).s, 200);
  assert.equal((await call('GET', '/chars/' + A, { token: t })).s, 410);
  assert.equal((await save(t, A, 1)).s, 410);
  const l = (await call('GET', '/chars', { token: t })).b; assert.equal(l.chars.length, 1); assert.equal(l.deleted[0].id, A);
  const w = await mf.getWorker();
  await w.scheduled({ cron: '17 19 * * *' });
  assert.equal((await call('POST', `/chars/${A}/undelete`, { token: t })).s, 200);
  assert.equal((await call('GET', '/chars/' + A, { token: t })).b.data.name, 'ホリ');
  await call('DELETE', '/chars/' + A, { token: t });
  await db.prepare('UPDATE chars SET deleted_at = ? WHERE id = ?').bind(Date.now() - 31 * 864e5, A).run();
  await w.scheduled({ cron: '17 19 * * *' });
  assert.equal((await call('POST', `/chars/${A}/undelete`, { token: t })).s, 404);
  for (const q of ['versions', 'ink', 'ink_versions', 'chars']) assert.equal(await db.prepare(`SELECT COUNT(*) n FROM ${q} WHERE id = ?`).bind(A).first('n'), 0);
  assert.equal((await call('GET', '/chars/' + B, { token: t })).s, 200);
});

test('履歴: 直近20回と、1日1回を30日', async () => {
  const t = await first(); await save(t, A, 0);
  const now = Date.now(), day = Math.floor((now + 9 * 36e5) / 864e5);
  for (let i = 1; i < 25; i++) await save(t, A, i, {}, { dig: { coin: i } });
  assert.equal((await call('GET', `/chars/${A}/history`, { token: t })).b.versions.length, 21);   // 直近20回と、その日の最初
  // 5日前の3回と、40日前の1回があったことにする
  await db.prepare('UPDATE versions SET day = ? WHERE rev IN (6,7,8)').bind(day - 5).run();
  await db.prepare('DELETE FROM versions WHERE rev = 9').run();
  await db.prepare("INSERT INTO versions SELECT id, 2, 'old-op-1', fmt, at, ?, rank, layer, wrote, device_id, data FROM versions WHERE rev = 10").bind(day - 40).run();
  for (let i = 25; i < 35; i++) await save(t, A, i);
  const v = (await call('GET', `/chars/${A}/history`, { token: t })).b.versions.map(x => x.rev);
  assert.deepEqual(v, [...Array.from({ length: 20 }, (_, i) => 35 - i), 8, 6, 1]);
  assert.equal((await call('GET', `/chars/${A}/history/8`, { token: t })).b.data.dig.coin, 7);
  assert.equal((await call('GET', `/chars/${A}/history/7`, { token: t })).s, 404);
});

test('筆跡: 足し合わせ、へった分で消さない。同時でも失わない', async () => {
  const t = await first(); await save(t, A, 0);
  const put = body => call('PUT', `/chars/${A}/ink`, { token: t, body }), get = async () => (await call('GET', `/chars/${A}/ink`, { token: t })).b.data;
  assert.equal(await get(), null);
  await put({ n: 5, f: { 一: 'AA', 二: 'BB' }, l: { 一: 'CC' }, x: [['一', 'DD']], w: { 一: 'EE' }, r: '一' });
  await put({ n: 7, f: { 一: 'ZZ', 三: 'FF' }, l: { 一: 'GG' }, x: [['一', 'DD'], ['二', 'HH']], w: {}, r: '三' });
  assert.deepEqual(await get(), { n: 7, f: { 一: 'AA', 二: 'BB', 三: 'FF' }, l: { 一: 'GG' }, x: [['一', 'DD'], ['二', 'HH']], w: { 一: 'EE' }, r: '三' });
  const rs = await Promise.all(['四', '五', '六'].map(k => put({ l: { [k]: 'AB' } })));
  assert.ok(rs.every(r => r.s === 200)); assert.equal(Object.keys((await get()).l).length, 4);
  for (const b of [{ f: { 一: '<b>' } }, { f: { a: 'AA' } }, { x: [['一', '"']] }, { r: '<' }, { z: 1 }]) assert.equal((await put(b)).s, 400);
  assert.equal((await call('PUT', `/chars/${B}/ink`, { token: t, body: { n: 1 } })).s, 404);
});

test('筆跡: 空の線では消えない。前の日の状態が7日残る', async () => {
  const t = await first(); await save(t, A, 0);
  const put = body => call('PUT', `/chars/${A}/ink`, { token: t, body });
  await put({ l: { 一: 'AA' }, w: { 一: 'BB' } }); await put({ l: { 一: '' }, w: { 一: '' } });
  assert.deepEqual((await call('GET', `/chars/${A}/ink`, { token: t })).b.data.l, { 一: 'AA' });
  await db.prepare('INSERT INTO ink_versions VALUES (?, 1, ?)').bind(A, '{}').run();
  await put({ l: { 一: 'CC' } }); await put({ l: { 一: 'DD' } });
  const r = (await db.prepare('SELECT data FROM ink_versions').all()).results;
  assert.equal(r.length, 1); assert.equal(JSON.parse(r[0].data).l['一'], 'AA');
});

test('IPv6 は、書き方がちがっても家ごとにまとめる。だれがつないだ端末か分かる', async () => {
  const t = await first(); let n = 0;
  for (let i = 1; i <= 15; i++) if ((await call('POST', '/register', { ip: `2400:4050::${i}:1`, body: { adminKey: 'x', name: 'x' } })).s === 403) n++;
  assert.equal(n, 10);
  assert.equal((await call('POST', '/register', { ip: '2400:4050:0:0:9:9:9:9', body: { adminKey: ADMIN, name: 'x' } })).s, 429);
  const p = (await call('POST', '/pair/new', { token: t })).b; await call('POST', '/pair/claim', { body: { code: p.code, name: 'スマホ' } });
  const d = (await call('GET', '/devices', { token: t })).b.devices; assert.equal(d.find(x => x.name === 'スマホ').invitedBy, d.find(x => x.me).id); assert.equal(d.find(x => x.me).invitedBy, null);
});

test('台数とキャラ数の上限', async () => {
  const t = await first(), ids = '23456789ABCDEFGHJKMNPQRSTUVWXYZ';
  for (let i = 0; i < 40; i++) assert.equal((await save(t, 'AAAA' + ids[i / 31 | 0] + ids[i % 31], 0)).s, 200);
  assert.equal((await save(t, 'ZZZZZZ', 0)).b.error, 'too_many_chars');
  for (let i = 0; i < 19; i++) await db.prepare('INSERT INTO devices (id, name, token_hash, created_at, seen_at) VALUES (?, ?, ?, 0, 0)').bind('d' + i, 'x', 'h' + i).run();
  const p = (await call('POST', '/pair/new', { token: t })).b;
  assert.equal((await call('POST', '/pair/claim', { body: { code: p.code, name: 'スマホ' } })).b.error, 'too_many_devices');
});

test('いちばん大きい記録と筆跡が入る', async () => {
  const t = await first(), ks = Array.from({ length: 1306 }, (_, i) => String.fromCharCode(0x4e00 + i));
  const m = Object.fromEntries(ks.map(k => [k, { n: 12, g: 5, a: 2, v: 3, d: 20450, gs: 1 }])), s = 'Ab'.repeat(65);
  assert.equal((await save(t, A, 0, {}, { m, kn: ks.join('') })).s, 200);
  const f = Object.fromEntries(ks.map(k => [k, s])), t0 = Date.now();
  assert.equal((await call('PUT', `/chars/${A}/ink`, { token: t, body: { n: 1, f, l: f, x: ks.slice(0, 300).map(k => [k, s]), w: {} } })).s, 200);
  assert.equal((await call('PUT', `/chars/${A}/ink`, { token: t, body: { n: 2, l: f } })).s, 200);
  assert.ok(Date.now() - t0 < 3000);
});
