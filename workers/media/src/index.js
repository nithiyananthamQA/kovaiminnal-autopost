// powercut-media (owner 30 Nov): PUT /<page>/<day>/<hash>.<ext> with the key stores a file in R2; GET gives it to anyone (Instagram and
// Facebook fetch the reel from its link). Every day: files older than a month go; above 4 GB the oldest go first ("keep the latest videos
// only"). A file of the last 3 days is never deleted: its reel may not be posted yet.
const MAX_AGE_DAYS = 30, KEEP_DAYS = 3, CAP = 4e9, DOWN_TO = 3e9, MAX_FILE = 95e6;
const DAY = 86400000;
const KEY = /^[a-z0-9_-]{2,40}\/\d{8}\/[0-9a-f]{16}\.(jpg|jpeg|png|webp|mp4|mp3)$/;
const TYPES = { jpg: "image/jpeg", jpeg: "image/jpeg", png: "image/png", webp: "image/webp", mp4: "video/mp4", mp3: "audio/mpeg" };

// files: [{key, size, uploaded: Date}] -> the keys to delete
export function toDelete(files, now) {
  const age = (f) => (now - f.uploaded.getTime()) / DAY;
  const gone = files.filter((f) => age(f) > MAX_AGE_DAYS);
  const left = files.filter((f) => age(f) <= MAX_AGE_DAYS).sort((a, b) => a.uploaded - b.uploaded);
  let total = left.reduce((n, f) => n + f.size, 0);
  if (total > CAP) {
    for (const f of left) {
      if (total <= DOWN_TO || age(f) < KEEP_DAYS) break;
      gone.push(f);
      total -= f.size;
    }
  }
  return gone.map((f) => f.key);
}

async function same(a, b) {      // compared as hashes: the time taken tells nothing about the key
  const h = async (s) => new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)));
  const [x, y] = [await h(a), await h(b)];
  return x.every((v, i) => v === y[i]);
}

export async function clean(env, now) {
  const files = [];
  let cursor;
  do {
    const r = await env.MEDIA.list({ cursor, limit: 1000 });
    files.push(...r.objects.map((o) => ({ key: o.key, size: o.size, uploaded: o.uploaded })));
    cursor = r.truncated ? r.cursor : undefined;
  } while (cursor);
  const del = toDelete(files, now);
  for (let i = 0; i < del.length; i += 1000) await env.MEDIA.delete(del.slice(i, i + 1000));
  console.log(`clean-up: ${files.length} files, ${(files.reduce((n, f) => n + f.size, 0) / 1e9).toFixed(2)} GB, ${del.length} deleted`);
  return del;
}

export default {
  async scheduled(event, env, ctx) {
    ctx.waitUntil(clean(env, event.scheduledTime));
  },
  async fetch(req, env) {
    const key = new URL(req.url).pathname.slice(1);
    if (!KEY.test(key)) return new Response("not found\n", { status: 404 });
    const type = TYPES[key.split(".").pop()];
    if (req.method === "PUT") {
      const auth = req.headers.get("Authorization") || "";
      if (!env.MEDIA_KEY || !(await same(auth, `Bearer ${env.MEDIA_KEY}`))) return new Response("no\n", { status: 403 });
      const n = Number(req.headers.get("Content-Length"));
      if (!n || n > MAX_FILE) return new Response("size\n", { status: 413 });
      await env.MEDIA.put(key, req.body, { httpMetadata: { contentType: type } });
      return new Response("stored\n", { status: 201 });
    }
    if (req.method !== "GET" && req.method !== "HEAD") return new Response("no\n", { status: 405 });
    const head = { "Content-Type": type, "Accept-Ranges": "bytes", "Cache-Control": "public, max-age=3600", "X-Content-Type-Options": "nosniff" };
    if (req.method === "HEAD") {
      const o = await env.MEDIA.head(key);
      return o ? new Response(null, { headers: { ...head, "Content-Length": String(o.size), ETag: o.httpEtag } }) : new Response(null, { status: 404 });
    }
    const m = /^bytes=(\d+)-(\d*)$/.exec(req.headers.get("Range") || "");
    if (m) {
      const meta = await env.MEDIA.head(key);
      if (!meta) return new Response("not found\n", { status: 404 });
      const from = Number(m[1]), to = Math.min(m[2] ? Number(m[2]) : meta.size - 1, meta.size - 1);
      if (from > to) return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${meta.size}` } });
      const o = await env.MEDIA.get(key, { range: { offset: from, length: to - from + 1 } });
      return new Response(o.body, { status: 206, headers: { ...head, "Content-Length": String(to - from + 1), "Content-Range": `bytes ${from}-${to}/${meta.size}` } });
    }
    const o = await env.MEDIA.get(key);
    return o ? new Response(o.body, { headers: { ...head, "Content-Length": String(o.size), ETag: o.httpEtag } }) : new Response("not found\n", { status: 404 });
  },
};
