export function Bean({pose = 'wave', className = ''}: {pose?: 'wave' | 'read' | 'sleep'; className?: string}) {
  return <svg viewBox="0 0 240 240" className={'bean ' + className} role="img" aria-label={pose === 'sleep' ? 'Bean resting beside a seedling' : 'Bean, your smiling little learning companion'}>
    <ellipse cx="120" cy="217" rx="74" ry="9" fill="#d4d9bc" opacity=".5"/>
    <path d="M85 172 Q57 188 52 165" fill="none" stroke="#ac7851" strokeWidth="13" strokeLinecap="round"/>
    <path d={pose === 'wave' ? 'M172 137 Q206 133 201 100' : 'M172 151 Q193 178 165 180'} fill="none" stroke="#ac7851" strokeWidth="13" strokeLinecap="round"/>
    <path d="M93 195l-9 17m62-16 10 17" stroke="#865f42" strokeWidth="13" strokeLinecap="round"/>
    <path d="M130 58 C99 41 59 66 61 115 C62 139 49 150 63 177 C82 217 151 219 175 183 C196 151 175 136 170 119 C165 98 167 80 150 74 C140 70 141 63 130 58Z" fill="#dcad78" stroke="#ab7a50" strokeWidth="3"/>
    <path d="M89 75q-26 14-20 43" fill="none" stroke="#f0cd9c" strokeWidth="7" strokeLinecap="round"/>
    <path d="M125 65Q114 37 125 22" fill="none" stroke="#59714b" strokeWidth="6" strokeLinecap="round"/>
    <path d="M123 45Q91 44 94 21Q119 18 123 45" fill="#92af76" stroke="#59714b" strokeWidth="2.5"/>
    <path d="M125 34Q132 8 153 15Q154 37 125 39" fill="#6e925e" stroke="#59714b" strokeWidth="2.5"/>
    {pose === 'sleep' ? <g stroke="#4c4435" strokeWidth="4" fill="none" strokeLinecap="round"><path d="m87 127q7 7 14 0m35 0q7 7 14 0"/></g> : <g fill="#4c4435"><ellipse cx="94" cy="125" rx="4" ry="6"/><ellipse cx="143" cy="125" rx="4" ry="6"/><circle cx="95" cy="123" r="1.3" fill="white"/><circle cx="144" cy="123" r="1.3" fill="white"/></g>}
    <ellipse cx="80" cy="139" rx="10" ry="5" fill="#d38e72" opacity=".6"/><ellipse cx="156" cy="139" rx="10" ry="5" fill="#d38e72" opacity=".6"/>
    <path d="M109 140q10 10 20 0" fill="none" stroke="#654b37" strokeWidth="3" strokeLinecap="round"/>
    {pose === 'read' && <g><path d="m70 159 49 9 48-9-4 38-44 9-45-9Z" fill="#f6ecd4" stroke="#6b8056" strokeWidth="3"/><path d="M119 169v36" stroke="#6b8056" strokeWidth="2"/><path d="m83 173 23 4m-22 5 21 4m25-9 24-4m-23 13 22-4" stroke="#c2b99c" strokeWidth="2"/></g>}
  </svg>;
}

export function Plant({variant = 0}: {variant?: number}) {
  return <svg viewBox="0 0 120 140" aria-hidden="true" className="plant-art"><ellipse cx="60" cy="128" rx="37" ry="5" fill="#e2e2cc"/><path d="m35 89 7 34q18 11 36 0l7-34Z" fill={variant ? '#d4a38b' : '#c4a77a'}/><path d="M31 88q29-9 58 0v9q-29 8-58 0Z" fill={variant ? '#dfb6a1' : '#d8bd94'}/><path d="M60 88V31" stroke="#6b8758" strokeWidth="4"/><path d="M60 72Q27 77 26 49q32-4 34 23m0-19Q91 57 96 26 65 21 60 53M59 37Q37 34 38 13q26 2 21 24" fill={variant ? '#91a981' : '#a8bd8a'} stroke="#6b8758" strokeWidth="2"/></svg>;
}
