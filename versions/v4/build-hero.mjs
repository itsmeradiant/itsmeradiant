import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { Resvg } from '@resvg/resvg-js';
import gifenc from 'gifenc';

const { GIFEncoder, applyPalette, quantize } = gifenc;
const require = createRequire(import.meta.url);
const iconDir = join(dirname(require.resolve('lucide-static/package.json')), 'icons');
const output = new URL('./assets/', import.meta.url);
const showPipeline = process.argv.includes('--pipeline');
mkdirSync(output, { recursive: true });

const themes = {
  light: {
    background: '#FBF8F3', panel: '#F4EFE7', tile: '#FCFAF6', border: '#E2D9CC',
    text: '#332D3C', muted: '#665B72', accent: '#6B4BA2', accentSoft: '#EDE3F8',
    success: '#346445', successSoft: '#E4EEDC',
  },
  dark: {
    background: '#141318', panel: '#1C1B22', tile: '#23212C', border: '#393343',
    text: '#EEEAF4', muted: '#B0A5BC', accent: '#C4AAF3', accentSoft: '#352B47',
    success: '#B0D4AA', successSoft: '#263A2D',
  },
};
const layouts = {
  desktop: { width: 896, height: 264, copyX: 38, copyY: 75, panelX: 492, panelY: 30, panelWidth: 374, nameSize: 46 },
  compact: { width: 430, height: 318, copyX: 24, copyY: 42, panelX: 24, panelY: 133, panelWidth: 382, nameSize: 38 },
};

const stages = [
  { label: 'Build', icon: 'package', status: 'Building', start: 0, done: 1.15 },
  { label: 'Scan', icon: 'shield-check', status: 'Scanning', start: 1.45, done: 2.55 },
  { label: 'Deploy', icon: 'cloud-upload', status: 'Deploying', start: 2.85, done: 3.9 },
];
const icons = Object.fromEntries([...stages.map(stage => stage.icon), 'check'].map(name => {
  const svg = readFileSync(join(iconDir, `${name}.svg`), 'utf8');
  const content = svg.slice(svg.indexOf('>', svg.indexOf('<svg')) + 1, svg.lastIndexOf('</svg>'));
  return [name, content];
}));

function icon(name, x, y, size, stroke) {
  return `<svg x="${x}" y="${y}" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="${stroke}" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">${icons[name]}</svg>`;
}

function frame(t, l, time) {
  const compact = l.width < 500;
  if (!showPipeline) {
    const width = compact ? l.width : 620;
    const height = compact ? 238 : 395;
    const x = compact ? 23 : 47;
    const quoteY = compact ? 99 : 165;
    const lineHeight = compact ? 43 : 51;
    return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" font-family="sans-serif">
      <rect width="${width}" height="${height}" fill="#261822"/>
      <text x="${x}" y="${compact ? 47 : 105}" font-family="monospace" font-size="${compact ? 12 : 14}" fill="#f2eef5">Anshul Choudhary · <tspan fill="#f1b9ca">@itsmeradiant</tspan></text>
      <text x="${x}" y="${quoteY}" font-size="${compact ? 42 : 51}" font-weight="700" letter-spacing="-2" fill="#f2eef5">“I never really<tspan x="${x}" dy="${lineHeight}">stopped trying to</tspan><tspan x="${x}" dy="${lineHeight}">break things.”</tspan></text>
    </svg>`;
  }
  const hero = `<svg xmlns="http://www.w3.org/2000/svg" width="${l.width}" height="${l.height}" viewBox="0 0 ${l.width} ${l.height}" font-family="sans-serif">
    <rect x=".5" y=".5" width="${l.width - 1}" height="${l.height - 1}" rx="22" fill="${t.background}" stroke="${t.border}"/>
    <g transform="translate(${l.copyX} ${l.copyY})">
      <text y="0" font-size="13" fill="${t.accent}" font-family="monospace">@itsmeradiant</text>
      <text y="${compact ? 42 : 56}" font-size="${l.nameSize}" font-weight="700" fill="${t.text}">Anshul Choudhary</text>
      <text y="${compact ? 67 : 90}" font-size="${compact ? 16 : 19}" fill="${t.muted}">DevSecOps &amp; cloud infrastructure</text>
    </g>`;

  const panelHeight = compact ? 160 : 204;
  const routeY = compact ? 81 : 103;
  const startX = 58;
  const step = (l.panelWidth - startX * 2) / 2;
  const current = stages.find(stage => time < stage.done);
  const status = current?.status ?? 'Deployed';
  const statusColor = current ? t.accent : t.success;
  const statusFill = current ? t.accentSoft : t.successSoft;

  const connections = stages.slice(0, -1).map((stage, index) => {
    const from = startX + step * index + 25;
    const to = from + step - 50;
    const progress = Math.min(1, Math.max(0, (time - stage.done) / (stages[index + 1].start - stage.done)));
    const position = from + (to - from) * progress;
    return `<path d="M${from} ${routeY}H${to}" stroke="${t.border}" stroke-width="2"/>
      <path d="M${from} ${routeY}H${position}" stroke="${t.accent}" stroke-width="2" opacity=".65"/>
      ${progress > 0 && progress < 1 ? `<circle cx="${position}" cy="${routeY}" r="4" fill="${t.accent}"/>` : ''}`;
  }).join('');

  const nodes = stages.map((stage, index) => {
    const x = startX + step * index;
    const complete = time >= stage.done;
    const running = time >= stage.start && !complete;
    const color = complete ? t.success : running ? t.accent : t.muted;
    const fill = complete ? t.successSoft : running ? t.accentSoft : t.tile;
    const pulse = running ? 1 + (time - stage.start) % 0.8 / 0.8 : 0;
    return `<g text-anchor="middle">
      ${running ? `<rect x="${x - 24 - pulse * 3}" y="${routeY - 24 - pulse * 3}" width="${48 + pulse * 6}" height="${48 + pulse * 6}" rx="16" fill="none" stroke="${t.accent}" opacity="${(2 - pulse) * 0.55}"/>` : ''}
      <rect x="${x - 24}" y="${routeY - 24}" width="48" height="48" rx="14" fill="${fill}" stroke="${running ? t.accent : t.border}"/>
      ${icon(stage.icon, x - 11, routeY - 11, 22, color)}
      ${complete ? `<circle cx="${x + 21}" cy="${routeY - 20}" r="8" fill="${t.panel}" stroke="${t.success}"/>${icon('check', x + 16, routeY - 25, 10, t.success)}` : ''}
      <text x="${x}" y="${routeY + 46}" font-size="14" font-weight="600" fill="${t.text}">${stage.label}</text>
    </g>`;
  }).join('');

  return `${hero}
    <g transform="translate(${l.panelX} ${l.panelY})">
      <rect x=".5" y=".5" width="${l.panelWidth - 1}" height="${panelHeight - 1}" rx="16" fill="${t.panel}" stroke="${t.border}"/>
      <text x="17" y="29" font-size="14" font-weight="600" fill="${t.text}">Delivery pipeline</text>
      <rect x="${l.panelWidth - 111}" y="12" width="98" height="25" rx="12.5" fill="${statusFill}"/>
      <circle cx="${l.panelWidth - 98}" cy="24.5" r="3" fill="${statusColor}"/>
      <text x="${l.panelWidth - 88}" y="28.5" font-family="monospace" font-size="11" fill="${statusColor}">${status}</text>
      ${connections}${nodes}
    </g>
  </svg>`;
}

function render(theme, layout, time) {
  return new Resvg(frame(theme, layout, time), {
    font: { defaultFontFamily: 'Arial', sansSerifFamily: 'Arial', monospaceFamily: 'Consolas' },
  }).render();
}

const frameDelay = 80;
const frameCount = 52;
for (const [themeName, theme] of Object.entries(themes)) {
  if (!showPipeline && themeName !== 'dark') continue;
  for (const [layoutName, layout] of Object.entries(layouts)) {
    const base = `hero-${showPipeline ? '' : 'quote-'}${layoutName}-${themeName}`;
    const still = render(theme, layout, Infinity);
    writeFileSync(new URL(`${base}.png`, output), still.asPng());
    if (!showPipeline) continue;

    const samples = [0.2, 1.65, 3, Infinity].map(time => render(theme, layout, time).pixels);
    const palette = quantize(Buffer.concat(samples), 255, { format: 'rgb565' });
    const transparentIndex = palette.length;
    const gif = GIFEncoder();
    let previous;
    for (let index = 0; index < frameCount; index++) {
      const time = index * frameDelay / 1000;
      const pixels = render(theme, layout, time).pixels;
      const indexed = applyPalette(pixels, palette, 'rgb565');
      for (let pixel = 0; pixel < indexed.length; pixel++) {
        if (pixels[pixel * 4 + 3] < 128) indexed[pixel] = transparentIndex;
      }
      // Card transparency is constant, so later frames only need changed pixels.
      const changes = previous ? indexed.map((color, pixel) =>
        color === previous[pixel] ? transparentIndex : color
      ) : indexed;
      gif.writeFrame(changes, layout.width, layout.height, {
        palette: index === 0 ? [...palette, [0, 0, 0]] : undefined,
        transparent: true, transparentIndex, dispose: 1, repeat: -1, delay: frameDelay,
      });
      previous = indexed;
    }
    gif.finish();
    writeFileSync(new URL(`${base}.gif`, output), gif.bytesView());
  }
}
