/**
 * Shared ticks for the Shamir V2 build app (build-app/ in uatxcavators-tbm).
 * Paste into Extensions > Apps Script of the "Shamir V2 build ticks" Google Sheet,
 * then Deploy > New deployment > Web app (Execute as: Me, Who has access: Anyone).
 * Sheet "ticks": id | done | by | at | note | eta | updated. Sheet "settings": key | value.
 */
const TICKS = 'ticks', SETTINGS = 'settings', COLS = ['id', 'done', 'by', 'at', 'note', 'eta', 'updated'];

function sheet_(name, head) {
  const ss = SpreadsheetApp.getActive();
  let s = ss.getSheetByName(name);
  if (!s) { s = ss.insertSheet(name); s.appendRow(head); }
  return s;
}
function list_() {
  const s = sheet_(TICKS, COLS), v = s.getDataRange().getValues(), jobs = {};
  for (let r = 1; r < v.length; r++) {
    const [id, done, by, at, note, eta] = v[r];
    if (!id) continue;
    jobs[id] = {done: done === true || done === 'TRUE', by: String(by || ''), at: at ? Number(at) : '', note: String(note || ''),
                eta: eta instanceof Date ? Utilities.formatDate(eta, 'America/Chicago', 'yyyy-MM-dd') : String(eta || '')};
  }
  const st = sheet_(SETTINGS, ['key', 'value']).getDataRange().getValues(), settings = {};
  for (let r = 1; r < st.length; r++) if (st[r][0]) settings[st[r][0]] = st[r][1];
  return {ok: true, jobs, settings};
}
function out_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
function doGet(e) { return out_(list_()); }
function doPost(e) {
  const lock = LockService.getScriptLock(); lock.waitLock(15000);
  try {
    const b = JSON.parse(e.postData.contents);
    if (b.action === 'set') {
      const s = sheet_(TICKS, COLS), v = s.getDataRange().getValues(), row = {};
      for (let r = 1; r < v.length; r++) row[v[r][0]] = r + 1;
      for (const it of b.items || []) {
        if (!/^[A-Z]\d{2,3}$/.test(it.id)) continue;
        let r = row[it.id];
        const cur = r ? s.getRange(r, 1, 1, COLS.length).getValues()[0] : [it.id, false, '', '', '', '', ''];
        const rec = it.rec || {};
        COLS.forEach((c, i) => { if (c in rec) cur[i] = rec[c] === null ? '' : rec[c]; });
        cur[0] = it.id; cur[6] = new Date();
        cur[2] = String(cur[2]).slice(0, 60); cur[4] = String(cur[4]).slice(0, 2000);
        if (r) s.getRange(r, 1, 1, COLS.length).setValues([cur]); else { s.appendRow(cur); row[it.id] = s.getLastRow(); }
      }
    } else if (b.action === 'settings') {
      const s = sheet_(SETTINGS, ['key', 'value']), v = s.getDataRange().getValues();
      for (const [k, val] of Object.entries(b.settings || {})) {
        let r = v.findIndex(x => x[0] === k);
        if (r > 0) s.getRange(r + 1, 2).setValue(val); else s.appendRow([k, val]);
      }
    }
    return out_(list_());
  } catch (err) {
    return out_({ok: false, error: String(err)});
  } finally { lock.releaseLock(); }
}
