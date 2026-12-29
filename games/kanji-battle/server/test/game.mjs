/* ゲームと、手元で動かしたサーバーをつないで、2台の端末で遊ぶ通しのテスト。Playwright（Chromium）がいる: npm run test:game */
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { readFileSync, existsSync } from 'node:fs';
import { extname } from 'node:path';
import { Miniflare, convertV4MiniflareOptions } from 'miniflare';
const { chromium } = createRequire(import.meta.url)('playwright');

const root = new URL('..', import.meta.url), read = p => readFileSync(new URL(p, root), 'utf8'), ADMIN = 'ABCDE-FGHJK-MNPQR-STUVW-XYZ23-4';
let api;
const web = createServer((q, r) => {
  const p = new URL(q.url, 'http://x').pathname.replace(/^\/g\//, '') || 'index.html', f = new URL('../' + p, root);
  if (!existsSync(f)) { r.statusCode = 404; return r.end(); }
  r.setHeader('Content-Type', { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8' }[extname(p)] || 'application/octet-stream');
  const b = readFileSync(f); r.end(p === 'index.html' ? b.toString().replace("connect-src 'none'", 'connect-src ' + api) : b);
}).listen(0);
const ORIGIN = 'http://localhost:' + web.address().port, GAME = ORIGIN + '/g/';
const mf = new Miniflare(convertV4MiniflareOptions({
  modules: ['src/index.js', 'src/shape.js', 'src/ink.js'].map(p => ({ type: 'ESModule', path: p, contents: read(p) })), modulesRoot: '.', compatibilityDate: '2026-12-01',
  d1Databases: ['DB'], bindings: { ADMIN_KEY: ADMIN, ALLOWED_ORIGINS: ORIGIN, ALLOWED_COUNTRIES: '' },
}));
api = (await mf.ready).origin;
const db = await mf.getD1Database('DB');
for (const s of read('migrations/0001_init.sql').split(';').map(s => s.trim()).filter(Boolean)) await db.prepare(s).run();

const br = await chromium.launch(), errs = [];
async function device(url = GAME) {
  const c = await br.newContext({ viewport: { width: 375, height: 667 } }), p = await c.newPage();
  p.on('pageerror', e => errs.push(e.message)); p.on('dialog', d => d.accept()); p.setDefaultTimeout(8000);
  await p.goto(url); return p;
}
const make = async (p, name) => { await p.click('#bN'); await p.fill('#nm', name); await p.click('#bNx'); await p.click('#bOK'); await p.waitForSelector('.hmw'); };
const sid = (p, i) => p.evaluate(i => DB.chars[i]?.sid, i), who = p => p.evaluate(() => DB.chars.map(c => c && [c.name, c.sid, c.from || '', c.dig?.coin || 0]).filter(Boolean));
/* 1回ほって、かいたことにする */
const play = (p, i, coin, k = '一') => p.evaluate(([i, coin, k]) => { const c = DB.chars[i], D = digInit(c); D.runs++; D.coin = coin; c.m[k] = { n: (c.m[k]?.n || 0) + 1, v: 1, d: 1 }; inkAdd(c, k, [[[10, 10], [200, 200]]], true, false); save(); }, [i, coin, k]);
const flush = p => p.evaluate(() => KBSync.flush({ ink: true })), top = p => p.evaluate(() => title()), text = p => p.innerText('#app');
const until = async (f, m) => { for (let i = 0; i < 80; i++) { if (await f()) return; await new Promise(r => setTimeout(r, 100)); } assert.fail(m); };
const step = async (n, f) => { await f(); console.log('ok', n); };
const shot = process.env.SHOT, snap = (p, n) => shot && p.screenshot({ path: `${shot}/${n}.png` });
const online = (p, on) => p.context().setOffline(!on);

let a, b, id;
try {
  await step('1台目: 管理用の鍵で登録。今いるキャラが送られる', async () => {
    a = await device(); await make(a, 'ホリ'); await play(a, 0, 5); await a.click('#bC'); await a.click('.syl'); await snap(a, 'connect');
    await a.click('summary'); await a.fill('#sA', 'ちがう'); await a.click('#sR'); await until(async () => /かぎが ちがいます/.test(await text(a)), 'まちがいの表示');
    await a.fill('#sA', ADMIN); await a.click('#sR'); await a.waitForSelector('#sP'); await flush(a); id = await sid(a, 0);
    assert.equal(await db.prepare('SELECT COUNT(*) n FROM chars WHERE id = ?').bind(id).first('n'), 1);
    assert.ok(!(await a.evaluate(() => JSON.stringify(localStorage))).includes('MNPQR'));   // 管理用の鍵は端末に残さない
  });
  await step('2台目: 数字でつなぐ。先にいた同じ名前のキャラは、べつのIDで残る', async () => {
    b = await device(); await make(b, 'ホリ'); await play(b, 0, 1); await b.click('#bC');
    await a.click('#sP'); await until(async () => /\d{4} \d{4}/.test(await a.innerText('#sK')), '数字'); const code = await a.innerText('#sK'); await snap(a, 'pair');
    await b.click('.syl'); await b.fill('#sC', code); await b.click('#sG'); await b.waitForSelector('#sO .btn'); assert.match(await b.innerText('#sO'), new RegExp(id.slice(0, 3) + '-' + id.slice(3))); await snap(b, 'list');
    await b.click('#sO .btn'); await until(async () => (await who(b)).length === 2, 'よぶ'); const w = await who(b);
    assert.deepEqual(w[1], ['ホリ', id, '', 5]); assert.notEqual(w[0][1], id);
    assert.ok(await b.evaluate(() => inkOf(DB.chars[1]).l['一']));
    await top(b); await snap(b, 'title');
  });
  await step('つづきから: Bで進めて、Aで開くと取り込む。筆跡も来る', async () => {
    await b.click('.who >> nth=1'); await b.waitForSelector('.hmw'); await play(b, 1, 50, '二'); await flush(b);
    await top(a); await a.click('.who'); await a.waitForSelector('.hmw'); assert.equal((await who(a))[0][3], 50); assert.ok(await a.evaluate(() => inkOf(DB.chars[0]).l['二']));
  });
  await step('見ただけでは、ずれたことにならない', async () => {
    await a.evaluate(() => { const D = digInit(DB.chars[0]); D.ld = 1; save(); }); await play(b, 1, 51); await flush(b); await flush(a);
    assert.equal((await who(a)).length, 1); await top(a); await a.click('.who'); await a.waitForSelector('.hmw'); assert.equal((await who(a))[0][3], 51);
  });
  await step('返事だけ失われても、分かれない', async () => {
    await a.route('**/v1/chars/' + id, async r => { if (r.request().method() === 'PUT') { await r.fetch(); await r.abort(); } else await r.continue(); });
    await play(a, 0, 60); await flush(a); await play(a, 0, 61); await flush(a); await a.unroute('**/v1/chars/' + id); await flush(a);
    assert.deepEqual((await who(a)).map(x => [x[1], x[3]]), [[id, 61]]);
    await top(b); await b.click('.who >> nth=1'); await b.waitForSelector('.hmw'); assert.equal((await who(b))[1][3], 61);
  });
  await step('返事が失われたあと、ほかの端末が進めても、分かれない', async () => {
    await a.route('**/v1/chars/' + id, async r => { if (r.request().method() === 'PUT') { await r.fetch(); await r.abort(); } else await r.continue(); });
    await play(a, 0, 62); await flush(a); await a.unroute('**/v1/chars/' + id);
    await top(b); await b.click('.who >> nth=1'); await b.waitForSelector('.hmw'); await play(b, 1, 63); await flush(b);
    await top(a); await a.click('.who'); await a.waitForSelector('.hmw'); assert.deepEqual((await who(a)).map(x => [x[1], x[3]]), [[id, 63]]);
  });
  await step('電波なしでも遊べる。ずれたら、上書きせず2つに分ける', async () => {
    await online(a, false); await top(a); await a.click('.who'); await a.waitForSelector('.hmw'); await play(a, 0, 100); await play(b, 1, 200); await flush(b);
    await online(a, true); await flush(a); await top(a); await until(async () => (await who(a)).length === 2, '元のキャラが入る');
    const w = await who(a); assert.deepEqual(w[0].slice(2), [id, 100]); assert.deepEqual(w[1], ['ホリ', id, '', 200]);
    await until(async () => /（2）/.test(await text(a)), '（2）'); await flush(a); assert.equal(await a.evaluate(() => inkOf(DB.chars[0]).l['一'] === inkOf(DB.chars[1]).l['一'] && DB.chars[0].iid !== DB.chars[1].iid), true); await snap(a, 'split');
  });
  await step('開いたままの画面: ほかの端末で進んでいたら知らせる', async () => {
    await a.click('.who >> nth=1'); await a.waitForSelector('.hmw'); await play(b, 1, 210); await flush(b);
    await a.evaluate(() => { const n = Date.now; Object.defineProperty(document, 'hidden', { get: () => window._h, configurable: true }); window._h = true; document.dispatchEvent(new Event('visibilitychange')); Date.now = () => n() + 7e4; window._h = false; document.dispatchEvent(new Event('visibilitychange')); });
    await a.waitForSelector('.syo button'); await snap(a, 'back'); await Promise.all([a.waitForNavigation(), a.click('.syo button')]); await a.waitForSelector('.hmw'); assert.equal((await who(a))[1][3], 210);
  });
  await step('まえの きろくは、べつのキャラとして出る', async () => {
    await a.click('#bS'); await snap(a, 'detail'); await a.click('#sH'); await a.waitForSelector('#sO .btn'); await snap(a, 'history'); await a.click('#sO .btn >> nth=-1'); await until(async () => (await who(a)).length === 3, '復元');
    const w = await who(a); assert.deepEqual(w[2].slice(2), [id, 5]); assert.equal(w[1][3], 210);
  });
  await step('この端末から外す・全部から消す・戻す', async () => {
    await a.click('.who >> nth=2'); await a.click('#bS'); await a.click('#sU'); await until(async () => (await who(a)).length === 2, '外す');
    await a.click('.who >> nth=1'); await a.click('#bS'); await a.click('#bD'); await until(async () => (await who(a)).length === 1, '消す');
    await top(b); await b.click('.who >> nth=1'); await until(async () => (await who(b)).length === 1, 'Bからも消える'); assert.match(await text(b), /けされました/);
    await b.click('.syl'); await b.click('#sX'); await b.waitForSelector('#sO .btn'); await b.click('#sO .btn'); await b.waitForSelector('#sP'); await until(async () => (await b.innerText('#sO')).includes(id.slice(3)), '一覧に戻る');
  });
  await step('名前: 送れない記号は知らせ、変えれば送れる', async () => {
    await top(b); await b.click('.who'); await b.click('#bS'); await b.click('#bNm'); await b.fill('#nm', '<b>"\'&'); await b.click('#bOK'); await flush(b); await top(b); assert.match(await b.innerText('.who'), /<b>"'&/);
    await b.click('.syl'); assert.match(await b.innerText('#sS'), /つかえない きごう/);
    await top(b); await b.click('.who'); await b.click('#bS'); await b.click('#bNm'); await b.fill('#nm', 'はな'); await b.click('#bOK'); await flush(b);
    assert.equal(await db.prepare("SELECT COUNT(*) n FROM chars WHERE name = 'はな'").first('n'), 1);
  });
  await step('サーバーから悪い記録が来ても、使わない・動かない', async () => {
    const real = await db.prepare('SELECT data FROM versions WHERE id = ? ORDER BY rev DESC').bind(id).first('data'), n = (await who(b)).length;
    for (const f of [d => { d.name = '<img src=x onerror=window.X=1>'; }, d => { d.dig.coin = '<img src=x onerror=window.X=1>'; }, d => { d.zz = 1; }]) {
      const d = JSON.parse(real); f(d); await db.prepare('UPDATE versions SET data = ? WHERE id = ?').bind(JSON.stringify(d), id).run();
      await top(b); await b.click('.syl'); await b.waitForSelector('#sO .btn'); await b.click(`.syr:has-text("${id.slice(3)}") .btn`); await until(async () => /つかえない きろく/.test(await text(b)), '断る'); assert.equal((await who(b)).length, n);
    }
    await db.prepare('UPDATE versions SET data = ? WHERE id = ?').bind(real, id).run();
    await db.prepare("UPDATE chars SET name = '<img src=x onerror=window.X=1>' WHERE id = ?").bind(id).run(); await top(b); await b.click('.syl'); await until(async () => !/よみこみちゅう/.test(await text(b)), '一覧'); assert.ok(!(await b.innerText('#sO')).includes(id.slice(3)));
    await db.prepare("UPDATE chars SET name = 'ホリ' WHERE id = ?").bind(id).run();
    // もし画面に入りこんでも、CSP で動かず、よそへも送れない
    assert.equal(await b.evaluate(async () => { const d = document.createElement('div'); d.innerHTML = '<img src="x" onerror="window.X=1"><iframe srcdoc="<script>parent.X=1</script>"></iframe>'; document.body.append(d); await sleep(300); d.remove(); let sent = 1; try { await fetch(location.origin.replace(/\d+$/, '1')); } catch { sent = 0; } return [window.X, sent].join(); }), ',0');
  });
  await step('QR: 読んで開くとつながる。値はアドレスに残らない。外した端末は使えなくなる', async () => {
    await top(a); await a.click('.syl'); let link; await a.route('**/pair/new', async r => { const x = await r.fetch(), j = await x.json(); link = j.link; await r.fulfill({ response: x, json: j }); });
    await a.click('#sP'); await until(() => link, 'リンク'); const c = await device(GAME + '#link=' + link); await c.waitForSelector('#sL'); assert.equal(new URL(c.url()).hash, ''); await c.click('#sL'); await c.waitForSelector('#sP');
    await top(a); await a.click('.syl'); await a.click('#sD'); await a.waitForSelector('.syr'); await snap(a, 'devices'); assert.equal(await a.locator('.syr').count(), 3);
    const o = a.locator('.syr').nth(2).locator('.btn'); await o.click(); await until(async () => /かぎが ちがいます/.test(await text(a)), '鍵なし'); await a.fill('#sA', ADMIN); await o.click(); await until(async () => await a.locator('.syr').count() === 2, '外す');
    await make2(c); await flush(c); await top(c); assert.match(await text(c), /はずされました/); assert.equal((await who(c)).length, 1);
  });
  await step('はみ出しがない（幅320）', async () => {
    for (const p of [a, b]) { await p.setViewportSize({ width: 320, height: 568 }); for (const f of ['title()', 'charDetail(0)', 'rename(0)']) { await p.evaluate(f); await p.waitForTimeout(150); assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), f); } }
  });
  assert.deepEqual(errs, []); console.log('全部 ok');
} catch (e) { console.error(e, '\n画面のエラー', errs); process.exitCode = 1; } finally { await br.close(); await mf.dispose(); web.close(); }
async function make2(p) { await top(p); await make(p, 'ゆき'); }
