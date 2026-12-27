/* Copies the newest encrypted backup from the hotel website into a private Google Drive folder, once a day.
   Runs inside the hotel's own Google account (script.google.com), so the website never holds a Google password.
   Set up: Project Settings > Script properties: BACKUP_URL (https://.../api/backup.php) and BACKUP_TOKEN. Then run setUp once. */
const FOLDER = 'Merica backups (encrypted)', KEEP = 60, MAX_AGE_HOURS = 36;

function setUp() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('copyBackup').timeBased().everyDays(1).atHour(5).create();
  copyBackup();
}

function copyBackup() {
  try {
    const p = PropertiesService.getScriptProperties();
    const r = UrlFetchApp.fetch(p.getProperty('BACKUP_URL'), { headers: { 'X-Backup-Token': p.getProperty('BACKUP_TOKEN') }, muteHttpExceptions: true });
    if (r.getResponseCode() !== 200) throw new Error('The website answered ' + r.getResponseCode());
    const h = Object.fromEntries(Object.entries(r.getHeaders()).map(([k, v]) => [k.toLowerCase(), v]));
    if (Date.now() / 1000 - Number(h['x-backup-time']) > MAX_AGE_HOURS * 3600) throw new Error('The newest backup is more than ' + MAX_AGE_HOURS + ' hours old');
    const found = DriveApp.getFoldersByName(FOLDER), folder = found.hasNext() ? found.next() : DriveApp.createFolder(FOLDER);
    const name = h['x-backup-name'];
    if (!folder.getFilesByName(name).hasNext()) folder.createFile(r.getBlob().setName(name));
    const files = [], it = folder.getFiles();
    while (it.hasNext()) { const f = it.next(); if (/^merica-\d{8}-\d{6}\.bak$/.test(f.getName())) files.push(f); }
    files.sort((a, b) => a.getName() < b.getName() ? 1 : -1).slice(KEEP).forEach(f => f.setTrashed(true));
  } catch (e) {
    MailApp.sendEmail(Session.getEffectiveUser().getEmail(), 'Merica backup did not reach Google Drive', String(e.message || e));
    throw e;
  }
}
