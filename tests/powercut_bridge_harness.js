// runs a bridge file with fake Google services: node powercut_bridge_harness.js <Code.gs> <input.json>; prints {out, rows, mails}
const fs = require('fs'), vm = require('vm');
const inp = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const grid = [new Array(31).fill('h')].concat(inp.rows.map((r) => r.slice())), mails = [], props = Object.assign({}, inp.props);
const range = (r, c, n = 1, m = 1) => ({
  getValues: () => Array.from({ length: n }, (_, i) => Array.from({ length: m }, (_, j) => (grid[r - 1 + i] || [])[c - 1 + j] ?? '')),
  getValue: () => (grid[r - 1] || [])[c - 1] ?? '',
  setValue: (v) => { grid[r - 1][c - 1] = v; },
  setValues: (vs) => vs.forEach((row, i) => { grid[r - 1 + i] = grid[r - 1 + i] || new Array(31).fill(''); row.forEach((v, j) => { grid[r - 1 + i][c - 1 + j] = v; }); }),
});
const sheet = { getLastRow: () => grid.length, getRange: range };
const ctx = {
  console, JSON, Date,
  ContentService: { MimeType: { JSON: 1 }, createTextOutput: (t) => ({ setMimeType: () => t }) },
  PropertiesService: { getScriptProperties: () => ({ getProperty: (k) => props[k] ?? null, setProperty: (k, v) => { props[k] = v; }, deleteProperty: (k) => { delete props[k]; } }) },
  SpreadsheetApp: { openById: () => ({ getSheetByName: () => sheet }) },
  Utilities: { formatDate: () => '30 Nov 2026, 10:00' },
  LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {}, tryLock: () => true }) },
  GmailApp: { sendEmail: (to, s) => mails.push(s) }, Logger: { log() {} },
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[2], 'utf8'), ctx);
const out = inp.calls.map((c) => {
  const e = { parameter: Object.assign({ key: c.key }, c.get || {}) };
  if (c.post) e.postData = { contents: JSON.stringify(c.post) };
  return JSON.parse(c.post ? ctx.doPost(e) : ctx.doGet(e));
});
process.stdout.write(JSON.stringify({ out, rows: grid.slice(1), mails }));
