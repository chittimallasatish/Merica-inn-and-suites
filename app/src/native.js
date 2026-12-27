// Phone features, with a plain browser fallback so the same code runs in the preview.
import { Capacitor } from '@capacitor/core';
import { App } from '@capacitor/app';
import { Browser } from '@capacitor/browser';
import { Haptics, ImpactStyle } from '@capacitor/haptics';
import { LocalNotifications } from '@capacitor/local-notifications';
import { Preferences } from '@capacitor/preferences';
import { Share } from '@capacitor/share';
import { SplashScreen } from '@capacitor/splash-screen';
import { StatusBar, Style } from '@capacitor/status-bar';
import { CapacitorBarcodeScanner, CapacitorBarcodeScannerTypeHint } from '@capacitor/barcode-scanner';
import { SecureStorage } from '@aparajita/capacitor-secure-storage';

export const isNative = Capacitor.isNativePlatform();
const quiet = p => Promise.resolve(p).catch(() => null);

export async function ready(onBack) {
  if (!isNative) return;
  quiet(StatusBar.setStyle({ style: Style.Light }));            // dark text on our white header
  quiet(SplashScreen.hide());
  App.addListener('backButton', () => { if (!onBack()) App.exitApp(); });
}
export const openUrl = url => isNative ? quiet(Browser.open({ url, toolbarColor: '#ffffff' })) : window.open(url, '_blank', 'noopener');
export const tap = () => isNative && quiet(Haptics.impact({ style: ImpactStyle.Light }));

// Sign-in tokens go in the iPhone Keychain / Android Keystore, never in ordinary app storage.
export const secret = {
  get: async k => isNative ? await quiet(SecureStorage.get(k)) : localStorage.getItem('s_' + k),
  set: (k, v) => isNative ? SecureStorage.set(k, v) : localStorage.setItem('s_' + k, v),
  del: k => isNative ? quiet(SecureStorage.remove(k)) : localStorage.removeItem('s_' + k)
};
export const store = {
  get: async k => { const { value } = await Preferences.get({ key: k }); try { return JSON.parse(value); } catch { return null; } },
  set: (k, v) => Preferences.set({ key: k, value: JSON.stringify(v) }),
  del: k => Preferences.remove({ key: k })
};
export async function share(text, url) {
  if (isNative || navigator.share) { await quiet(Share.share({ text, url })); return 'shared'; }
  await navigator.clipboard.writeText(url); return 'copied';
}
// '' = closed without scanning, null = this device can't scan
export async function scan(instructions) {
  if (!isNative) return null;
  try { const r = await CapacitorBarcodeScanner.scanBarcode({ hint: CapacitorBarcodeScannerTypeHint.QR_CODE, scanInstructions: instructions }); return r.ScanResult || ''; }
  catch (e) { return /cancel|closed/i.test(e?.message || '') ? '' : null; }
}
export async function setReminders(list) {
  if (!isNative) return false;
  await quiet(LocalNotifications.cancel({ notifications: [{ id: 1 }, { id: 2 }] }));
  if (!list.length) return true;
  const p = await quiet(LocalNotifications.requestPermissions());
  if (p?.display !== 'granted') return false;
  const ok = await quiet(LocalNotifications.schedule({ notifications: list.map(r => ({ id: r.id, title: r.title, body: r.body, schedule: { at: r.at, allowWhileIdle: true } })) }));
  return !!ok;
}
