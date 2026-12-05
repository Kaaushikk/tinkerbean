import {useState} from 'react';
import {Monitor, Moon, Sun} from 'lucide-react';
import {setThemePreference, useAppearance} from './appearance';
import type {ThemePreference} from './appearance';

export default function AppearancePicker() {
  const {preference} = useAppearance();
  const [error, setError] = useState('');
  const choices: {value: ThemePreference; label: string; icon: typeof Sun}[] = [
    {value: 'light', label: 'Light', icon: Sun}, {value: 'dark', label: 'Dark', icon: Moon}, {value: 'system', label: 'Follow device', icon: Monitor},
  ];
  return <div className="appearance-picker"><div role="group" aria-label="Color theme" className="appearance-options">{choices.map(({value, label, icon: Icon}) => <button type="button" key={value} aria-pressed={preference === value} onClick={() => {
    setError(''); void setThemePreference(value).catch(() => setError('Your theme changed, but couldn’t be saved. Please try again.'));
  }}><Icon size={19}/><span>{label}</span></button>)}</div><p className="appearance-note">A little light, or a quieter evening. Follow device changes with your device’s appearance.</p>{error && <p role="alert">{error}</p>}</div>;
}
