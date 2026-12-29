import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve, sep } from 'node:path';
import { pathToFileURL } from 'node:url';

const originals = process.argv[2]
  ? pathToFileURL(resolve(process.argv[2]) + sep)
  : new URL('../v2/assets/generated/', import.meta.url);
const output = new URL('./assets/', import.meta.url);
mkdirSync(output, { recursive: true });

const projects = {
  ultramegactfdsuperduperdeployinator9000: {
    colors: { light: '#7253a9', dark: '#c3b1f2' },
    drawing: `
      <rect x="6" y="7" width="36" height="34" rx="6"/>
      <path d="M6 18.5h36M6 29.5h36" opacity=".55"/>
      <path d="M24 13h11m-11 11h11m-11 11h11" opacity=".45"/>
      <g fill="currentColor" stroke="none">
        <circle class="rack-led" cx="13" cy="13" r="1.8"/>
        <circle class="rack-led" cx="13" cy="24" r="1.8" style="animation-delay:.35s"/>
        <circle class="rack-led" cx="13" cy="35" r="1.8" style="animation-delay:.7s"/>
      </g>`,
    motion: `
      .rack-led{animation:rack-led 4.6s ease-in-out infinite}
      @keyframes rack-led{0%,100%{opacity:.38}18%,70%{opacity:1}89%{opacity:.38}}`,
  },
  'epic-free-watcher': {
    colors: { light: '#aa4d61', dark: '#f3bdc1' },
    drawing: `
      <path d="M15 17h17c4.2 0 6.9 2.6 7.8 6.5l1.7 7.1c.9 3.6-1.6 6.4-4.8 5.8-2-.4-3.6-2.2-5.7-5.4H17c-2.4 3.5-4.1 5.2-6.1 5.4-3.1.4-5.4-2-4.5-5.7l1.7-7.2c.9-3.9 3.5-6.5 6.9-6.5Z"/>
      <path d="M15 21.5v7m-3.5-3.5h7"/>
      <circle cx="30" cy="23" r=".65" fill="currentColor"/>
      <circle cx="34" cy="27" r=".65" fill="currentColor"/>
      <path class="game-alert" d="M35 8h8m-4-4v8"/>`,
    motion: `
      .game-alert{transform-box:fill-box;transform-origin:center;animation:game-alert 4.6s ease-out infinite}
      @keyframes game-alert{0%,100%{opacity:.45;transform:scale(.75)}14%{opacity:1;transform:scale(1.25)}24%,65%{opacity:1;transform:scale(1)}}`,
  },
  'tryhackme-rooms': {
    colors: { light: '#9a571d', dark: '#f6cd9d' },
    drawing: `
      <rect x="9" y="6" width="31" height="36" rx="5"/>
      <path d="M25 16h9m-9 8h9m-9 8h9" opacity=".48"/>
      <path class="room-check" pathLength="1" d="m15 16 2 2 3.5-4"/>
      <path class="room-check" pathLength="1" d="m15 24 2 2 3.5-4" style="animation-delay:.32s"/>
      <path class="room-check" pathLength="1" d="m15 32 2 2 3.5-4" style="animation-delay:.64s"/>`,
    motion: `
      .room-check{stroke-dasharray:1;animation:room-check 4.6s ease-in-out infinite}
      @keyframes room-check{0%,100%{stroke-dashoffset:1;opacity:0}16%,76%{stroke-dashoffset:0;opacity:1}88%{stroke-dashoffset:0;opacity:0}}`,
  },
  'grub-themes': {
    colors: { light: '#47734c', dark: '#b0d4aa' },
    drawing: `
      <rect x="5" y="8" width="38" height="31" rx="5"/>
      <path d="M5 16h38" opacity=".6"/>
      <path d="M11 12h.1m4 0h.1"/>
      <rect class="boot-selection" x="10" y="20" width="28" height="6" rx="2" fill="currentColor" fill-opacity=".22" stroke="none"/>
      <path d="M15 23h16m-16 8h16" opacity=".8"/>`,
    motion: `
      .boot-selection{animation:boot-selection 4.6s ease-in-out infinite}
      @keyframes boot-selection{0%,24%,100%{transform:translateY(0)}34%,82%{transform:translateY(8px)}}`,
  },
};

for (const [repo, { colors, drawing, motion }] of Object.entries(projects)) {
  for (const [theme, color] of Object.entries(colors)) {
    const file = `repo-${repo}-${theme}.svg`;
    const original = readFileSync(new URL(file, originals), 'utf8');
    const oldIcon = /<g class="bob"[^>]*>[^]*?<\/g>/;
    if (!oldIcon.test(original)) throw new Error(`Missing original icon in ${file}`);
    const icon = `<g aria-hidden="true" transform="translate(28 23)" color="${color}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${drawing}\n</g>`;
    const card = original.replace(oldIcon, icon)
      .replace(/^  \.bob.*\n  @keyframes bob.*\n/m, '')
      .replace('</style>', `${motion}
      @media (prefers-reduced-motion:reduce){.rack-led,.game-alert,.room-check,.boot-selection{animation:none!important}}
    </style>`);
    writeFileSync(new URL(file, output), card);
  }
}
