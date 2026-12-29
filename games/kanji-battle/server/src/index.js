/* かんじほりびとの同期サーバー（Cloudflare Workers + D1）。使い方と決まりは ../README.md */
import { okId, okName, checkSave, checkInk } from './shape.js';
import { mergeInk } from './ink.js';

const MAX_CHAR = 400_000, MAX_INK = 1_500_000;   // 送れる大きさ（バイト）
const MIN = 60e3, DAY = 864e5;
const PAIR_MS = 5 * MIN;          // つなぐ数字の期限
const MAX_DEVICES = 20, MAX_CHARS = 40;   // キャラは、消して30日たっていないものも数える
const KEEP_LAST = 20, KEEP_DAYS = 30, KEEP_INK = 7;
const LIMIT_MS = 10 * MIN, LIMIT_IP = 10, LIMIT_CODE = 50;   // 10分あたりの試せる回数（IPごと／8けたの数字は全体でも）

class Err extends Error { constructor(status, code, extra) { super(code); this.status = status; this.extra = extra; } }
const jstDay = t => Math.floor((t + 9 * 3600e3) / DAY);
const b64u = a => btoa(String.fromCharCode(...a)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const random = n => b64u(crypto.getRandomValues(new Uint8Array(n)));
const sha = async s => b64u(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s))));
const list = s => (s || '').split(',').map(x => x.trim()).filter(Boolean);
const normKey = s => String(s || '').toUpperCase().replace(/[^0-9A-Z]/g, '');

export default {
  async fetch(req, env) {
    const origin = req.headers.get('Origin'), okOrigin = list(env.ALLOWED_ORIGINS).includes(origin);
    const head = { 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', 'Content-Security-Policy': "default-src 'none'; frame-ancestors 'none'", Vary: 'Origin' };
    if (okOrigin) Object.assign(head, {
      'Access-Control-Allow-Origin': origin,
      'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE',
      'Access-Control-Allow-Headers': 'Authorization, Content-Type, X-Admin-Key',
      'Access-Control-Max-Age': '7200',
    });
    const send = (status, body) => Response.json(body, { status, headers: head });
    try {
      if (!okOrigin) throw new Err(403, 'origin');
      if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: head });
      const cs = list(env.ALLOWED_COUNTRIES);
      if (cs.length && !cs.includes(req.cf?.country)) throw new Err(403, 'country');
      if (normKey(env.ADMIN_KEY).length < 20) throw new Err(503, 'not_configured');
      return send(200, await route(req, env));
    } catch (e) {
      if (e instanceof Err) return send(e.status, { error: e.message, ...e.extra });
      console.error(e?.message);   // 記録の中身は出さない
      return send(503, { error: 'unavailable' });   // 無料枠を使い切ったときも、ここに来る
    }
  },
  async scheduled(ev, env) { await cleanup(env, Date.now()); },
};

async function route(req, env) {
  const [v, a, b, c, d, ...rest] = new URL(req.url).pathname.split('/').slice(1), M = req.method;
  if (v !== 'v1' || rest.length) throw new Err(404, 'not_found');
  const at = (m, ...p) => M === m && [a, b, c, d].every((x, i) => p[i] === '*' ? !!x : x === p[i]);

  /* 端末の鍵なしで呼べるのは、この2つだけ */
  if (at('POST', 'register')) return register(req, env);
  if (at('POST', 'pair', 'claim')) return claim(req, env);

  const dev = await auth(req, env);
  if (at('POST', 'pair', 'new')) return pairNew(env, dev);
  if (at('GET', 'devices')) return devices(env, dev);
  if (at('DELETE', 'devices', '*')) return removeDevice(req, env, dev, b);
  if (at('GET', 'chars')) return chars(env);
  if (a === 'chars' && b) {
    if (!okId(b)) throw new Err(400, 'id');
    if (at('GET', 'chars', '*')) return getChar(req, env, b);
    if (at('PUT', 'chars', '*')) return putChar(req, env, dev, b);
    if (at('DELETE', 'chars', '*')) return setDeleted(env, b, true);
    if (at('POST', 'chars', '*', 'undelete')) return setDeleted(env, b, false);
    if (at('GET', 'chars', '*', 'history')) return history(env, b);
    if (at('GET', 'chars', '*', 'history', '*')) return getVersion(env, b, d);
    if (at('GET', 'chars', '*', 'ink')) return getInk(env, b);
    if (at('PUT', 'chars', '*', 'ink')) return putInk(req, env, b);
  }
  throw new Err(404, 'not_found');
}

/* 大きすぎるものは、読み切る前にやめる */
async function readJson(req, max) {
  const chunks = []; let n = 0;
  if (req.body) for await (const c of req.body) { n += c.byteLength; if (n > max) throw new Err(413, 'too_large'); chunks.push(c); }
  try {
    const o = JSON.parse(await new Blob(chunks).text());
    if (o && typeof o === 'object') return o;
  } catch { }
  throw new Err(400, 'json');
}

/* ---------- 端末 ---------- */
async function auth(req, env) {
  const t = /^Bearer ([\w-]{43})$/.exec(req.headers.get('Authorization') || '')?.[1];
  const dev = t && await env.DB.prepare('SELECT id, name, seen_at FROM devices WHERE token_hash = ?').bind(await sha(t)).first();
  if (!dev) throw new Err(401, 'token');
  const now = Date.now();
  if (now - dev.seen_at > 60 * MIN) await env.DB.prepare('UPDATE devices SET seen_at = ? WHERE id = ?').bind(now, dev.id).run();
  return dev;
}

/* IPv6 は、家ごとの範囲（先頭の64ビット）でまとめる。「::」の省略は、もどしてから切る */
export const ipGroup = ip => {
  if (!ip.includes(':')) return ip;
  const [a, b] = ip.toLowerCase().split('::').map(s => s ? s.split(':') : []);
  if (b) while (a.length + b.length < 8) a.push('0');
  return [...a, ...(b || [])].slice(0, 4).map(s => s.replace(/^0+(?=.)/, '')).join(':');
};

/* 試した回数を、確かめる前に数える（同時にたくさん送っても、すり抜けない）。IPはそのまま残さない */
async function countTry(req, env, kind, all) {
  let ip = req.headers.get('CF-Connecting-IP') || '?';
  ip = ipGroup(ip);
  const now = Date.now(), w = Math.floor(now / LIMIT_MS);
  const hit = async (k, max) => {
    const old = await env.DB.prepare('SELECT n FROM attempts WHERE k = ?').bind(k).first('n');
    if (old >= max) throw new Err(429, 'too_many');   // 上限のあとは書き込まない（無料枠を守る）
    const n = await env.DB.prepare('INSERT INTO attempts (k, n, expires_at) VALUES (?, 1, ?) ON CONFLICT (k) DO UPDATE SET n = n + 1 RETURNING n').bind(k, now + 2 * LIMIT_MS).first('n');
    if (n > max) throw new Err(429, 'too_many');
  };
  await hit(`${kind}:${w}:${await sha(ip + normKey(env.ADMIN_KEY))}`, LIMIT_IP);
  if (all) await hit(`${kind}:${w}`, all);
}

async function checkAdmin(req, env, key) {
  await countTry(req, env, 'admin');
  const [a, b] = await Promise.all([sha(normKey(key)), sha(normKey(env.ADMIN_KEY))]);
  if (a !== b) throw new Err(403, 'admin_key');   // ハッシュどうしの比較なので、かかる時間から鍵は推測できない
}

async function addDevice(env, name, by = null) {
  if (!okName(name, 20)) throw new Err(400, 'invalid', { field: 'name' });
  const id = random(9), token = random(32), now = Date.now();
  const r = await env.DB.prepare('INSERT INTO devices (id, name, token_hash, created_at, seen_at, invited_by) SELECT ?1, ?2, ?3, ?4, ?4, ?6 WHERE (SELECT COUNT(*) FROM devices) < ?5').bind(id, name, await sha(token), now, MAX_DEVICES, by).run();
  if (!r.meta.changes) throw new Err(409, 'too_many_devices');
  return { deviceId: id, name, token };
}

async function register(req, env) {
  const b = await readJson(req, 2000);
  await checkAdmin(req, env, b.adminKey);
  return addDevice(env, b.name);
}

const pairHash = (env, kind, s) => sha(`${kind}:${s}:${normKey(env.ADMIN_KEY)}`);
async function pairNew(env, dev) {
  const m = new Uint32Array(1); do crypto.getRandomValues(m); while (m[0] >= 42e8);   // かたよりをなくす
  const code = String(m[0] % 1e8).padStart(8, '0'), link = random(24), expiresAt = Date.now() + PAIR_MS;
  await env.DB.prepare('INSERT OR REPLACE INTO pair_codes (device_id, code_hash, link_hash, expires_at) VALUES (?, ?, ?, ?)')
    .bind(dev.id, await pairHash(env, 'code', code), await pairHash(env, 'link', link), expiresAt).run();
  return { code, link, expiresAt };
}
async function claim(req, env) {
  const b = await readJson(req, 2000), byLink = typeof b.link === 'string';
  if (!okName(b.name, 20)) throw new Err(400, 'invalid', { field: 'name' });   // 数字をむだに使わない
  const v = byLink ? b.link : String(b.code || '').normalize('NFKC').replace(/\D/g, '');
  await countTry(req, env, byLink ? 'link' : 'code', byLink ? 0 : LIMIT_CODE);
  const n = await env.DB.prepare('SELECT COUNT(*) AS n FROM devices').first('n');
  if (n >= MAX_DEVICES) throw new Err(409, 'too_many_devices');
  const hit = await env.DB.prepare(`DELETE FROM pair_codes WHERE ${byLink ? 'link_hash' : 'code_hash'} = ? AND expires_at > ? RETURNING device_id`)
    .bind(await pairHash(env, byLink ? 'link' : 'code', v), Date.now()).first();
  if (!hit) throw new Err(403, 'code');
  return addDevice(env, b.name, hit.device_id);
}

async function devices(env, dev) {
  const { results } = await env.DB.prepare('SELECT id, name, invited_by AS invitedBy, created_at AS createdAt, seen_at AS seenAt FROM devices ORDER BY created_at').all();
  return { devices: results.map(d => ({ ...d, me: d.id === dev.id })) };
}
async function removeDevice(req, env, dev, id) {
  if (id !== dev.id) await checkAdmin(req, env, req.headers.get('X-Admin-Key'));   // ほかの端末を外すのは、管理用の鍵がいる
  const [r] = await env.DB.batch([
    env.DB.prepare('DELETE FROM devices WHERE id = ?').bind(id),
    env.DB.prepare('DELETE FROM pair_codes WHERE device_id = ?').bind(id),
  ]);
  if (!r.meta.changes) throw new Err(404, 'not_found');
  return { ok: true };
}

/* ---------- キャラ ---------- */
async function chars(env) {
  const { results } = await env.DB.prepare(`SELECT c.id, c.origin, c.rev, c.name, c.color, c.rank, c.layer, c.wrote, c.updated_at AS updatedAt, c.deleted_at AS deletedAt, d.name AS device
    FROM chars c LEFT JOIN devices d ON d.id = c.device_id ORDER BY c.updated_at DESC`).all();
  return { chars: results.filter(c => !c.deletedAt), deleted: results.filter(c => c.deletedAt) };
}
async function live(env, id) {
  const c = await env.DB.prepare('SELECT rev, op, fmt, origin, deleted_at FROM chars WHERE id = ?').bind(id).first();
  if (!c) throw new Err(404, 'not_found');
  if (c.deleted_at) throw new Err(410, 'deleted');
  return c;
}
async function getChar(req, env, id) {
  const c = await live(env, id);
  if (new URL(req.url).searchParams.get('rev') === String(c.rev)) return { rev: c.rev, same: true };
  const v = await env.DB.prepare('SELECT rev, fmt, data FROM versions WHERE id = ? ORDER BY rev DESC LIMIT 1').bind(id).first();
  return { rev: v.rev, fmt: v.fmt, origin: c.origin, data: JSON.parse(v.data) };
}

/* 保存。base は、端末が最後に取り込んだ版番号。サーバーの版とちがえば断る（409）。
   op は送るたびの番号、tried は base のあとに送って返事が来なかった op。
   届いたのに返事だけ失われたとき、自分の記録とぶつかったと間違えないために使う */
async function putChar(req, env, dev, id) {
  const b = await readJson(req, MAX_CHAR), bad = checkSave(b);
  if (bad) throw new Err(400, 'invalid', { field: bad });
  const now = Date.now(), { name, color, rank, layer = 0 } = b.data, DB = env.DB;
  const cur = await DB.prepare('SELECT rev, op, fmt, deleted_at FROM chars WHERE id = ?').bind(id).first();
  let write;
  if (cur) {
    if (cur.deleted_at) throw new Err(410, 'deleted');
    if (cur.op === b.op) return { rev: cur.rev };
    if (cur.fmt > b.fmt) throw new Err(409, 'old_game', { rev: cur.rev });   // 古いゲームで、新しい形の記録をこわさない
    if (cur.rev !== b.base && !(b.tried || []).includes(cur.op)) {
      // 届いたあとに、ほかの端末が続きを遊んでいた: ぶつかりではない。取り込みなおせばよい
      if (await DB.prepare('SELECT 1 FROM versions WHERE id = ? AND op = ?').bind(id, b.op).first()) return { rev: cur.rev, stale: true };
      throw new Err(409, 'conflict', { rev: cur.rev });
    }
    write = DB.prepare('UPDATE chars SET rev = rev + 1, op = ?1, fmt = ?2, name = ?3, color = ?4, rank = ?5, layer = ?6, wrote = ?7, device_id = ?8, updated_at = ?9 WHERE id = ?10 AND rev = ?11 AND deleted_at IS NULL')
      .bind(b.op, b.fmt, name, color, rank, layer, b.wrote, dev.id, now, id, cur.rev);
  } else {
    if (b.base > 0) throw new Err(404, 'not_found');
    write = DB.prepare(`INSERT INTO chars (op, fmt, name, color, rank, layer, wrote, device_id, updated_at, id, origin, rev)
      SELECT ?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, ?10, ?11, 1 WHERE (SELECT COUNT(*) FROM chars) < ?12 ON CONFLICT (id) DO NOTHING`)
      .bind(b.op, b.fmt, name, color, rank, layer, b.wrote, dev.id, now, id, b.origin ?? null, MAX_CHARS);
  }
  /* batch は、全部できるか、全部やめるか。先をこされて write が空ぶりなら、版も足されない */
  const rev = (cur ? cur.rev : 0) + 1;
  const [w] = await DB.batch([
    write,
    DB.prepare(`INSERT OR IGNORE INTO versions (id, rev, op, fmt, at, day, rank, layer, wrote, device_id, data)
      SELECT id, rev, op, fmt, ?3, ?4, rank, layer, wrote, device_id, ?5 FROM chars WHERE id = ?1 AND op = ?2`).bind(id, b.op, now, jstDay(now), JSON.stringify(b.data)),
    DB.prepare('DELETE FROM versions WHERE id = ?1 AND rev <= ?2 AND (day < ?3 OR rev NOT IN (SELECT MAX(rev) FROM versions WHERE id = ?1 GROUP BY day UNION SELECT MIN(rev) FROM versions WHERE id = ?1 GROUP BY day))')
      .bind(id, rev - KEEP_LAST, jstDay(now) - KEEP_DAYS),
  ]);
  if (w.meta.changes) return { rev };
  const c = await DB.prepare('SELECT rev, op FROM chars WHERE id = ?').bind(id).first();
  if (!c) throw new Err(409, 'too_many_chars');
  if (c.op === b.op) return { rev: c.rev };
  throw new Err(409, 'conflict', { rev: c.rev });
}

async function setDeleted(env, id, del) {
  const r = await env.DB.prepare(`UPDATE chars SET deleted_at = ? WHERE id = ? AND deleted_at IS ${del ? '' : 'NOT '}NULL`).bind(del ? Date.now() : null, id).run();
  if (!r.meta.changes && !await env.DB.prepare('SELECT 1 FROM chars WHERE id = ?').bind(id).first()) throw new Err(404, 'not_found');
  return { ok: true };
}

/* 履歴は読むだけ。戻すときは、ゲームが新しいIDのキャラとして保存しなおす */
async function history(env, id) {
  await live(env, id);
  const { results } = await env.DB.prepare('SELECT v.rev, v.at, v.rank, v.layer, v.wrote, d.name AS device FROM versions v LEFT JOIN devices d ON d.id = v.device_id WHERE v.id = ? ORDER BY v.rev DESC').bind(id).all();
  return { versions: results };
}
async function getVersion(env, id, rev) {
  await live(env, id);
  const v = await env.DB.prepare('SELECT rev, fmt, data FROM versions WHERE id = ? AND rev = ?').bind(id, Number(rev) || 0).first();
  if (!v) throw new Err(404, 'not_found');
  return { rev: v.rev, fmt: v.fmt, data: JSON.parse(v.data) };
}

/* ---------- 筆跡 ---------- */
async function getInk(env, id) {
  await live(env, id);
  const r = await env.DB.prepare('SELECT data FROM ink WHERE id = ?').bind(id).first();
  return { data: r ? JSON.parse(r.data) : null };
}
async function putInk(req, env, id) {
  const add = await readJson(req, MAX_INK), bad = checkInk(add);
  if (bad) throw new Err(400, 'invalid', { field: bad });
  await live(env, id);
  for (let i = 0; i < 4; i++) {   // 同時に送られたら、読みなおして足しなおす
    const cur = await env.DB.prepare('SELECT rev, data FROM ink WHERE id = ?').bind(id).first();
    const data = JSON.stringify(mergeInk(cur ? JSON.parse(cur.data) : {}, add));
    if (cur && cur.data === data) return { ok: true };
    if (new TextEncoder().encode(data).length > MAX_INK) throw new Err(413, 'too_large');
    /* その日はじめて変えるとき、前の状態を残す（7日。もどすときは README の手順） */
    const today = jstDay(Date.now());
    if (cur) await env.DB.batch([
      env.DB.prepare('INSERT OR IGNORE INTO ink_versions (id, day, data) SELECT id, ?2, data FROM ink WHERE id = ?1').bind(id, today),
      env.DB.prepare('DELETE FROM ink_versions WHERE id = ?1 AND day <= ?2').bind(id, today - KEEP_INK),
    ]);
    const r = cur
      ? await env.DB.prepare('UPDATE ink SET rev = rev + 1, data = ? WHERE id = ? AND rev = ?').bind(data, id, cur.rev).run()
      : await env.DB.prepare('INSERT INTO ink (id, rev, data) VALUES (?, 1, ?) ON CONFLICT (id) DO NOTHING').bind(id, data).run();
    if (r.meta.changes) return { ok: true };
  }
  throw new Err(503, 'busy');
}

/* ---------- 毎日の片づけ ---------- */
async function cleanup(env, now) {
  const old = now - KEEP_DAYS * DAY, gone = 'SELECT id FROM chars WHERE deleted_at < ?';
  await env.DB.batch([
    env.DB.prepare('DELETE FROM pair_codes WHERE expires_at < ?').bind(now),
    env.DB.prepare('DELETE FROM attempts WHERE expires_at < ?').bind(now),
    env.DB.prepare(`DELETE FROM versions WHERE id IN (${gone})`).bind(old),
    env.DB.prepare(`DELETE FROM ink_versions WHERE id IN (${gone})`).bind(old),
    env.DB.prepare(`DELETE FROM ink WHERE id IN (${gone})`).bind(old),
    env.DB.prepare('DELETE FROM chars WHERE deleted_at < ?').bind(old),
  ]);
}
