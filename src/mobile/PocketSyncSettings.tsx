import {useState} from 'react';
import {QrCode, RotateCcw} from 'lucide-react';
import {nativeSync, usePocketSync} from './pocketSync';

export default function PocketSyncSettings({sync}: {sync: ReturnType<typeof usePocketSync>}) {
  const [code, setCode] = useState('');
  return <section className="p-setting-card">
    <h2>Sync with laptop</h2>
    <p>Keep the progress you’ve earned on both devices. Sync runs when your laptop is awake, Tinkerbean is open, and both devices are on the same Wi-Fi.</p>
    {!nativeSync ? <p>Open the installed Android app to pair your phone.</p> : sync.paired ? <>
      <p role="status">{sync.busy ? 'Syncing…' : sync.status || 'Phone paired. Waiting for your laptop.'}</p>
      <button className="p-button secondary full" disabled={sync.busy} onClick={() => void sync.syncNow()}><RotateCcw size={17}/> Sync now</button>
      <button className="p-button subtle full" disabled={sync.busy} onClick={() => void sync.forget()}>Forget this laptop</button>
    </> : <>
      <p>On your laptop, open <strong>Settings → Progress sync → Show pairing code</strong>.</p>
      <button className="p-button secondary full" disabled={!sync.ready || sync.busy} onClick={() => void sync.scan()}><QrCode size={18}/> Scan pairing code</button>
      <label>Or paste the pairing code<input value={code} autoComplete="off" autoCapitalize="none" spellCheck={false} onChange={event => setCode(event.target.value)} /></label>
      <button className="p-button primary full" disabled={!sync.ready || sync.busy || !code.trim()} onClick={() => void sync.connect(code)}>{sync.busy ? 'Pairing…' : 'Pair and sync'}</button>
    </>}
    {sync.error && <p className="p-error" role="alert">{sync.error}</p>}
  </section>;
}
