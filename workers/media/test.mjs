// node workers/media/test.mjs - the storage Worker against a fake R2 (no network)
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
const mod = await import("data:text/javascript," + encodeURIComponent(readFileSync(new URL("./src/index.js", import.meta.url), "utf8")));
const { toDelete, clean, default: w } = mod;
const now = Date.parse("2026-12-31T20:30:00Z"), d = (n) => new Date(now - n * 86400000);
const f = (key, days, mb = 46) => ({ key, size: mb * 1e6, uploaded: d(days) });

assert.deepEqual(toDelete([f("new", 1), f("29", 29), f("31", 31)], now), ["31"]);      // a month
assert.deepEqual(toDelete([f("a", 20, 1000), f("b", 10, 1000), f("c", 5, 1000), f("d", 4, 900)], now), []);      // 3.9 GB: nothing
assert.deepEqual(toDelete([f("c", 5, 1500), f("a", 20, 1500), f("b", 10, 1500)], now), ["a"]);      // 4.5 GB: oldest first, down to 3 GB
assert.deepEqual(toDelete([f("x", 1, 3000), f("y", 2, 3000)], now), []);      // the last 3 days are never deleted, whatever the size
assert.deepEqual(toDelete([f("old", 9, 500), f("x", 1, 3000), f("y", 2, 3000)], now), ["old"]);
assert.deepEqual(toDelete([], now), []);

const store = new Map();
const R2 = {
  async put(k, body, o) { store.set(k, { data: new Uint8Array(await new Response(body).arrayBuffer()), type: o.httpMetadata.contentType, at: new Date(now) }); },
  async head(k) { const o = store.get(k); return o ? { size: o.data.length, httpEtag: '"e"' } : null; },
  async get(k, o = {}) { const x = store.get(k); if (!x) return null; const r = o.range; return { body: r ? x.data.slice(r.offset, r.offset + r.length) : x.data, size: x.data.length, httpEtag: '"e"' }; },
  async list({ cursor, limit }) { const all = [...store.keys()], i = Number(cursor || 0), n = Math.min(limit, 2); const part = all.slice(i, i + n);
    return { objects: part.map((k) => ({ key: k, size: store.get(k).data.length, uploaded: store.get(k).at })), truncated: i + n < all.length, cursor: String(i + n) }; },
  async delete(ks) { for (const k of ks) store.delete(k); },
};
const env = { MEDIA: R2, MEDIA_KEY: "secret" }, U = "https://m.example/", K = "salemminnal/20261231/0123456789abcdef.mp4";
const put = (key, auth, body = "hello video", len = undefined) => w.fetch(new Request(U + key, { method: "PUT", body, headers: { Authorization: auth, "Content-Length": String(len ?? body.length) } }), env);
assert.equal((await put(K, "Bearer wrong")).status, 403);
assert.equal((await put(K, "")).status, 403);
assert.equal((await w.fetch(new Request(U + K, { method: "PUT", body: "x", headers: { Authorization: "Bearer undefined", "Content-Length": "1" } }), { MEDIA: R2 })).status, 403);      // no key set
assert.equal((await put("../etc/passwd", "Bearer secret")).status, 404);
assert.equal((await put("salemminnal/20261231/0123456789abcdef.html", "Bearer secret")).status, 404);      // only pictures, videos, sound
assert.equal((await put(K, "Bearer secret", "x", 96e6)).status, 413);
assert.equal(store.size, 0);
assert.equal((await put(K, "Bearer secret")).status, 201);
const get = async (h = {}, m = "GET", k = K) => w.fetch(new Request(U + k, { method: m, headers: h }), env);
let r = await get();
assert.deepEqual([r.status, r.headers.get("Content-Type"), await r.text()], [200, "video/mp4", "hello video"]);
r = await get({ Range: "bytes=6-" });
assert.deepEqual([r.status, r.headers.get("Content-Range"), await r.text()], [206, "bytes 6-10/11", "video"]);
assert.equal((await get({ Range: "bytes=99-" })).status, 416);
r = await get({}, "HEAD");
assert.deepEqual([r.status, r.headers.get("Content-Length")], [200, "11"]);
assert.equal((await get({}, "HEAD", K.replace("0123", "ffff"))).status, 404);      // post.py links_alive: a deleted file is made again
assert.equal((await get({}, "DELETE")).status, 405);
assert.equal((await get({}, "GET", "")).status, 404);      // no listing of what is stored

store.clear();
for (let i = 0; i < 7; i++) store.set(`salemminnal/20261201/${String(i).padStart(16, "0")}.mp4`, { data: new Uint8Array(1), at: d(i < 3 ? 40 : 1) });
assert.equal((await clean(env, now)).length, 3);      // every page of the list is read
assert.equal(store.size, 4);
console.log("media worker ok");
