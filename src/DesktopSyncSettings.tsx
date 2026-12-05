import {useEffect, useState} from 'react';
import {QrCode} from 'lucide-react';
import QRCode from 'qrcode';
import {api} from './api';

export default function DesktopSyncSettings({onChange}: {onChange: () => Promise<void>}) {
  const [host, setHost] = useState('');
  const [enabled, setEnabled] = useState(false);
  const [code, setCode] = useState('');
  const [image, setImage] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  useEffect(() => {api<{enabled: boolean; host: string}>('/sync/status').then(value => {
    setEnabled(value.enabled); setHost(value.host);
  }).catch(() => setError('Couldn’t read the laptop’s sync settings.'));}, []);

  async function showCode() {
    setBusy(true); setError('');
    try {
      const result = await api<{code: string}>('/sync/pair', {host});
      setEnabled(true);
      setCode(result.code);
      setImage(await QRCode.toDataURL(result.code, {width: 268, margin: 3}));
      await onChange();
    } catch (error) {setError((error as Error).message);}
    finally {setBusy(false);}
  }
  async function disconnect() {
    setBusy(true); setError('');
    try {
      await api('/sync/disable', {});
      setEnabled(false); setCode(''); setImage('');
      await onChange();
    } catch (error) {setError((error as Error).message);}
    finally {setBusy(false);}
  }
  return <section className="settings-card">
    <div className="settings-title"><QrCode size={22}/><h2>Progress sync</h2></div>
    <p>Pair your Android app on the same Wi-Fi to merge the progress you’ve earned on both devices.</p>
    <label className="field-label">Laptop Wi-Fi address<input value={host} maxLength={15} placeholder="192.168.1.20" onChange={event => setHost(event.target.value)}/></label>
    <div className="settings-buttons">
      <button className="button primary" disabled={busy} onClick={() => void showCode()}>Show pairing code</button>
      {enabled && <button className="text-button" disabled={busy} onClick={() => void disconnect()}>Disconnect phones</button>}
    </div>
    {code && <>
      {image && <img src={image} alt="Scan this pairing QR code with Tinkerbean on your phone" width={268} height={268} style={{marginTop: 16, maxWidth: '100%'}}/>}
      <p>On your phone, open <strong>Settings → Sync with laptop → Scan pairing code</strong>.</p>
      <label className="field-label">Pairing code for manual entry<input readOnly value={code} onFocus={event => event.target.select()}/></label>
    </>}
    {error && <p role="alert" className="notice error">{error}</p>}
  </section>;
}
