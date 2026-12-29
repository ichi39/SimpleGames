/* 筆跡は足し合わせる。端末の容量不足で消えた字があっても、サーバーの字は残る。
   f（最初の字）は先にあった方、l（最後の字）と w（壁の字）は新しく来た方。x は重なりを除いて新しい300個 */
const some = m => Object.fromEntries(Object.entries(m || {}).filter(([, v]) => v));   // 空の線では、前の字を消さない
export function mergeInk(old, add) {
  const seen = new Set(), x = [];
  for (const e of [...(old.x || []), ...(add.x || [])]) { const k = e[0] + e[1]; if (!seen.has(k)) { seen.add(k); x.push(e); } }
  const o = { n: Math.max(old.n || 0, add.n || 0), f: { ...some(add.f), ...old.f }, l: { ...old.l, ...some(add.l) }, x: x.slice(-300), w: { ...old.w, ...some(add.w) } };
  const r = add.r || old.r; if (r) o.r = r;
  return o;
}
