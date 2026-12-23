#!/usr/bin/env node
// Standalone 15-viewport Playwright DOM & responsive layout auditor (library + CLI).
// Ported and decoupled from DeadInternetStudios/100x-engineer-skill (MIT, v0.1.10).
//
// Usage:
//   node dom-audit.mjs <url-or-html-file> [--matrix standard|all|phone|tablet|desktop]
//                      [--viewports 390x844@3,1440x900@1] [--playwright <path-to-playwright>]
//                      [--min-tap 40] [--min-font 11] [--json]

import fs from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

export const VIEWPORTS = {
  'phone-se': { w: 320, h: 568, dpr: 2, touch: true },
  'phone-small': { w: 360, h: 640, dpr: 2, touch: true },
  phone: { w: 390, h: 844, dpr: 3, touch: true },
  'phone-large': { w: 430, h: 932, dpr: 3, touch: true },
  'phone-landscape': { w: 844, h: 390, dpr: 3, touch: true },
  'phone-small-landscape': { w: 640, h: 360, dpr: 2, touch: true },
  'fold-narrow': { w: 280, h: 653, dpr: 3, touch: true },
  tablet: { w: 820, h: 1180, dpr: 2, touch: true },
  'tablet-landscape': { w: 1180, h: 820, dpr: 2, touch: true },
  'short-desktop': { w: 1024, h: 600, dpr: 1, touch: false },
  laptop: { w: 1280, h: 720, dpr: 1, touch: false },
  desktop: { w: 1440, h: 900, dpr: 1, touch: false },
  'desktop-hd': { w: 1920, h: 1080, dpr: 1, touch: false },
  'desktop-qhd': { w: 2560, h: 1440, dpr: 1, touch: false },
  ultrawide: { w: 3440, h: 1440, dpr: 1, touch: false },
};

export const MATRICES = {
  standard: ['phone', 'phone-small', 'phone-landscape', 'tablet', 'desktop', 'desktop-hd'],
  phone: ['phone-se', 'phone-small', 'phone', 'phone-large', 'phone-landscape', 'phone-small-landscape'],
  tablet: ['tablet', 'tablet-landscape'],
  desktop: ['short-desktop', 'laptop', 'desktop', 'desktop-hd', 'desktop-qhd', 'ultrawide'],
  all: Object.keys(VIEWPORTS),
};

const SETTLE_CAP_MS = 2500;
const SEVERITY_ORDER = { broken: 0, weak: 1, info: 2 };

export function parseViewports(list) {
  return String(list)
    .split(',')
    .map((item) => item.trim())
    .filter(Boolean)
    .map((item) => {
      const m = /^(\d{2,5})x(\d{2,5})(?:@(\d+(?:\.\d+)?))?$/.exec(item);
      if (!m) throw new Error(`Bad viewport "${item}". Use WIDTHxHEIGHT or WIDTHxHEIGHT@DPR.`);
      const w = Number(m[1]);
      const h = Number(m[2]);
      const dpr = m[3] ? Number(m[3]) : 1;
      return { name: `${w}x${h}`, w, h, dpr, touch: Math.min(w, h) <= 844 && dpr >= 2 };
    });
}

export function viewportsFor(matrix) {
  const names = MATRICES[matrix];
  if (!names) throw new Error(`Unknown matrix "${matrix}". Choose one of: ${Object.keys(MATRICES).join(', ')}`);
  return names.map((name) => ({ name, ...VIEWPORTS[name] }));
}

export function resolveTarget(target, cwd = process.cwd()) {
  if (/^[a-z][a-z0-9+.-]*:\/\//i.test(target)) return target;
  if (/^(localhost|127\.0\.0\.1|\[::1\])(:\d+)?(\/|$)/.test(target)) return `http://${target}`;
  let file = path.resolve(cwd, target);
  if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
  if (!fs.existsSync(file)) throw new Error(`${target} is not a URL and no such file exists.`);
  return pathToFileURL(file).href;
}

// Runs inside the browser via page.evaluate; must be completely self-contained.
export function collectChecks({ touch, minTap = 40, minFont = 11, deviceWidth }) {
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  const dpr = window.devicePixelRatio || 1;
  const findings = [];
  const examined = { elements: 0, interactive: 0, textElements: 0, canvases: 0, images: 0, skipped: 0 };
  const INTERACTIVE = 'a[href], button, input:not([type="hidden"]), select, textarea, summary, [role="button"], [role="link"], [role="tab"], [role="menuitem"], [role="checkbox"], [role="switch"], [onclick], [tabindex]:not([tabindex="-1"])';
  const esc = (value) => (window.CSS && CSS.escape ? CSS.escape(value) : value);

  const selectorOf = (el) => {
    const parts = [];
    for (let node = el; node && node.nodeType === 1 && parts.length < 4; node = node.parentElement) {
      if (node.id) { parts.unshift(`#${esc(node.id)}`); break; }
      const classes = (node.getAttribute('class') || '').trim().split(/\s+/).filter(Boolean).slice(0, 2);
      parts.unshift(node.tagName.toLowerCase() + classes.map((c) => `.${esc(c)}`).join(''));
    }
    return parts.join(' > ');
  };
  const textOf = (el) => (el.innerText || el.getAttribute('aria-label') || el.getAttribute('title') || el.value || '').trim().replace(/\s+/g, ' ').slice(0, 48);
  const rectOf = (el) => {
    const r = el.getBoundingClientRect();
    return { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height) };
  };
  const skippedCache = new WeakMap();
  const skipped = (el) => {
    if (skippedCache.has(el)) return skippedCache.get(el);
    const parent = el.parentElement;
    const hidden = Boolean(parent) && (
      skipped(parent)
      || (parent.tagName === 'DETAILS' && !parent.open && el.tagName !== 'SUMMARY')
      || getComputedStyle(parent).contentVisibility === 'hidden'
    );
    skippedCache.set(el, hidden);
    return hidden;
  };
  const isVisible = (el) => {
    const s = getComputedStyle(el);
    if (s.display === 'none' || s.visibility === 'hidden' || s.visibility === 'collapse' || Number(s.opacity) === 0 || skipped(el)) return false;
    const r = el.getBoundingClientRect();
    return r.width >= 1 && r.height >= 1;
  };
  const ownText = (el) => Array.from(el.childNodes).some((n) => n.nodeType === 3 && n.nodeValue.trim().length > 0);
  const add = (check, severity, el, detail) => {
    findings.push({ check, severity, sel: el ? selectorOf(el) : '', text: el ? textOf(el) : '', detail, rect: el ? rectOf(el) : undefined });
  };
  const more = (check, severity, extra, what) => {
    if (extra > 0) findings.push({ check, severity, sel: '', text: '', detail: `${extra} more ${what}`, count: extra });
  };
  const safe = (name, fn) => {
    try { fn(); } catch (error) { findings.push({ check: 'checker', severity: 'info', sel: '', text: '', detail: `${name} failed: ${error.message}` }); }
  };
  const scrollerCache = new WeakMap();
  const inScroller = (el) => {
    for (let node = el.parentElement; node && node !== document.body && node !== document.documentElement; node = node.parentElement) {
      if (!scrollerCache.has(node)) {
        const s = getComputedStyle(node);
        scrollerCache.set(node, /(auto|scroll)/.test(s.overflowX) && node.scrollWidth > node.clientWidth + 1);
      }
      if (scrollerCache.get(node)) return true;
    }
    return false;
  };

  const ELEMENT_CAP = 4000;
  const allElements = Array.from(document.querySelectorAll('body *'));
  const all = allElements.slice(0, ELEMENT_CAP);
  const visible = all.filter(isVisible);
  examined.elements = visible.length;
  examined.skipped = Math.max(0, allElements.length - ELEMENT_CAP);
  if (examined.skipped > 0) {
    findings.push({ check: 'notExamined', severity: 'weak', sel: '', text: '', detail: `${examined.skipped} elements beyond ${ELEMENT_CAP} were not checked`, count: 1 });
  }
  const meaningful = (el) => ownText(el) || el.matches(INTERACTIVE) || /^(IMG|CANVAS|VIDEO|SVG|INPUT|SELECT|TEXTAREA)$/i.test(el.tagName);
  const visuallyHidden = (el) => { const r = el.getBoundingClientRect(); return r.width <= 2 && r.height <= 2; };

  safe('blank', () => {
    const hasText = (document.body.innerText || '').trim().length > 0;
    if (!hasText && !document.querySelector('canvas, img, video, svg')) {
      findings.push({ check: 'blank', severity: 'broken', sel: 'body', text: '', detail: 'page renders no text, canvas, image or svg' });
    }
  });

  safe('zoomedOut', () => {
    if (!touch || !deviceWidth || vw <= deviceWidth * 1.02) return;
    findings.push({ check: 'zoomedOut', severity: 'broken', sel: 'html', text: '', detail: `layout is ${vw}px wide on a ${deviceWidth}px screen; add width=device-width viewport meta` });
  });

  safe('overflowX', () => {
    const width = Math.max(document.documentElement.scrollWidth, document.body ? document.body.scrollWidth : 0);
    if (width > vw + 1) {
      findings.push({ check: 'overflowX', severity: 'broken', sel: 'html', text: '', detail: `page is ${width}px wide in a ${vw}px viewport (${width - vw}px overflow)` });
    }
  });

  safe('offscreen', () => {
    const hits = [];
    for (const el of visible) {
      if (!meaningful(el) || el.ownerSVGElement) continue;
      if (el.closest('[aria-hidden="true"]') && !el.matches(INTERACTIVE)) continue;
      const s = getComputedStyle(el);
      if (s.pointerEvents === 'none' && !ownText(el)) continue;
      const r = el.getBoundingClientRect();
      const fixed = s.position === 'fixed';
      const cutLeft = r.left < -1 && r.right > 1;
      const cutRight = r.right > vw + 1 && r.left < vw - 1;
      const cutBottom = fixed && r.bottom > vh + 1 && r.top < vh - 1;
      const cutTop = fixed && r.top < -1 && r.bottom > 1;
      if (!(cutLeft || cutRight || cutBottom || cutTop)) continue;
      if (!fixed && inScroller(el)) continue;
      hits.push({ el, over: Math.max(-r.left, r.right - vw, fixed ? r.bottom - vh : 0, fixed ? -r.top : 0) });
    }
    hits.sort((a, b) => b.over - a.over);
    for (const hit of hits.slice(0, 8)) add('offscreen', 'broken', hit.el, `cut off by ${Math.round(hit.over)}px at screen edge`);
    more('offscreen', 'broken', hits.length - 8, 'elements cut off at screen edge');
  });

  safe('unreachable', () => {
    let count = 0;
    for (const el of visible) {
      if (!el.matches(INTERACTIVE)) continue;
      const r = el.getBoundingClientRect();
      const outside = r.right <= 0 || r.left >= vw;
      if (!outside || inScroller(el) || getComputedStyle(el).position === 'fixed') continue;
      if (count++ < 6) add('unreachable', 'weak', el, 'interactive element sits fully outside viewport with no scroller');
    }
    more('unreachable', 'weak', count - 6, 'interactive elements outside viewport');
  });

  safe('truncated', () => {
    let count = 0;
    let extraImportant = 0;
    for (const el of visible) {
      if (!ownText(el)) continue;
      examined.textElements += 1;
      const s = getComputedStyle(el);
      if (s.display === 'inline' || el.tagName === 'INPUT' || visuallyHidden(el)) continue;
      const xClip = /(hidden|clip)/.test(s.overflowX) && el.scrollWidth > el.clientWidth + 1;
      const yClip = /(hidden|clip)/.test(s.overflowY) && el.scrollHeight > el.clientHeight + 2;
      if (!xClip && !yClip) continue;
      const important = el.matches(INTERACTIVE) || Boolean(el.closest('button, a[href], [role="button"], label, h1, h2, h3, th, [role="tab"]'));
      const how = xClip ? `horizontally by ${el.scrollWidth - el.clientWidth}px` : `vertically by ${el.scrollHeight - el.clientHeight}px`;
      if (count++ < 12) add('truncated', important ? 'broken' : 'weak', el, `text clipped ${how}${s.textOverflow === 'ellipsis' ? ' (ellipsis)' : ''}`);
      else if (important) extraImportant += 1;
    }
    more('truncated', extraImportant > 0 ? 'broken' : 'weak', count - 12, 'elements with clipped text');
  });

  safe('spill', () => {
    const boxCache = new WeakMap();
    const isBox = (node) => {
      if (boxCache.has(node)) return boxCache.get(node);
      const s = getComputedStyle(node);
      const alpha = (color) => {
        const m = color.match(/rgba?\(([^)]+)\)/);
        if (!m) return color === 'transparent' ? 0 : 1;
        const parts = m[1].split(/[\s,/]+/).filter(Boolean);
        return parts.length >= 4 ? parseFloat(parts[3]) : 1;
      };
      const border = ['Top', 'Right', 'Bottom', 'Left'].some((side) => (
        parseFloat(s[`border${side}Width`]) > 0 && s[`border${side}Style`] !== 'none' && alpha(s[`border${side}Color`]) > 0.05
      ));
      const result = alpha(s.backgroundColor) > 0.05 || s.backgroundImage !== 'none' || border;
      boxCache.set(node, result);
      return result;
    };
    const range = document.createRange();
    const hits = [];
    for (const el of visible) {
      if (!ownText(el) || el.ownerSVGElement || el.closest('[aria-hidden="true"]') || visuallyHidden(el)) continue;
      if (getComputedStyle(el).position === 'fixed' || inScroller(el)) continue;
      let box = null;
      for (let node = el; node && node !== document.body && node !== document.documentElement; node = node.parentElement) {
        if (isBox(node)) { box = node; break; }
      }
      if (!box) continue;
      const bs = getComputedStyle(box);
      const br = box.getBoundingClientRect();
      if (br.width * br.height > vw * vh * 0.6) continue;
      let left = Infinity, right = -Infinity, top = Infinity, bottom = -Infinity;
      for (const node of el.childNodes) {
        if (node.nodeType !== 3 || !node.nodeValue.trim()) continue;
        range.selectNodeContents(node);
        for (const r of range.getClientRects()) {
          if (r.width < 1 || r.height < 1) continue;
          left = Math.min(left, r.left);
          right = Math.max(right, r.right);
          top = Math.min(top, r.top);
          bottom = Math.max(bottom, r.bottom);
        }
      }
      if (!Number.isFinite(left)) continue;
      const clipsX = /(hidden|clip|auto|scroll)/.test(bs.overflowX);
      const clipsY = /(hidden|clip|auto|scroll)/.test(bs.overflowY);
      const side = [
        !clipsX && left < br.left - 2 ? ['left', br.left - left] : null,
        !clipsX && right > br.right + 2 ? ['right', right - br.right] : null,
        !clipsY && top < br.top - 3 ? ['top', br.top - top] : null,
        !clipsY && bottom > br.bottom + 3 ? ['bottom', bottom - br.bottom] : null,
      ].filter(Boolean).sort((a, b) => b[1] - a[1])[0];
      if (side) hits.push({ el, box, side: side[0], by: side[1] });
    }
    hits.sort((a, b) => b.by - a.by);
    for (const hit of hits.slice(0, 10)) {
      const where = hit.box === hit.el ? 'its own box' : selectorOf(hit.box);
      add('spill', hit.by >= 6 ? 'broken' : 'weak', hit.el, `text spills outside ${where} by ${Math.round(hit.by)}px on ${hit.side}`);
    }
    const rest = hits.slice(10);
    more('spill', rest.some((h) => h.by >= 6) ? 'broken' : 'weak', rest.length, 'elements with text spilling out of their box');
  });

  safe('tapTargets', () => {
    const targets = visible.filter((el) => el.matches(INTERACTIVE) && !el.disabled);
    examined.interactive = targets.length;
    if (!touch) return;
    let count = 0;
    for (const el of targets) {
      if (el.tagName === 'A' && getComputedStyle(el).display === 'inline') continue;
      let r = el.getBoundingClientRect();
      if (el.tagName === 'INPUT' && /^(checkbox|radio)$/.test(el.type)) {
        const label = el.closest('label') || (el.id ? document.querySelector(`label[for="${esc(el.id)}"]`) : null);
        if (label) r = label.getBoundingClientRect();
      }
      if (Math.min(r.width, r.height) >= minTap - 0.5) continue;
      if (count++ < 15) add('tinyTap', 'weak', el, `${Math.round(r.width)}x${Math.round(r.height)}px touch target (min ${minTap}px)`);
    }
    more('tinyTap', 'weak', count - 15, `touch targets under ${minTap}px`);
  });

  safe('tinyText', () => {
    if (!minFont) return;
    const sizes = new Map();
    for (const el of visible) {
      if (!ownText(el)) continue;
      const size = parseFloat(getComputedStyle(el).fontSize);
      if (size >= minFont - 0.01) continue;
      const key = size.toFixed(1);
      if (!sizes.has(key)) sizes.set(key, { el, count: 0 });
      sizes.get(key).count += 1;
    }
    for (const [size, { el, count }] of sizes) add('tinyText', 'weak', el, `${count} text element${count === 1 ? '' : 's'} at ${size}px (min ${minFont}px)`);
  });

  safe('overlap', () => {
    const takesClicks = (node) => {
      const s = getComputedStyle(node);
      const r = node.getBoundingClientRect();
      return s.display !== 'none' && s.visibility === 'visible' && s.pointerEvents !== 'none' && r.width >= 1 && r.height >= 1;
    };
    const modal = Array.from(document.querySelectorAll('[aria-modal="true"], dialog[open]')).find(takesClicks);
    const interactive = visible.filter((el) => el.matches(INTERACTIVE) && (!modal || modal.contains(el)));
    const targets = interactive.slice(0, 250);
    const rects = targets.map((el) => el.getBoundingClientRect());
    let count = 0;
    for (let i = 0; i < targets.length; i += 1) {
      for (let j = i + 1; j < targets.length; j += 1) {
        if (targets[i].contains(targets[j]) || targets[j].contains(targets[i])) continue;
        const a = rects[i], b = rects[j];
        const w = Math.min(a.right, b.right) - Math.max(a.left, b.left);
        const h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (w <= 0 || h <= 0) continue;
        const share = (w * h) / Math.min(a.width * a.height, b.width * b.height);
        if (share < 0.3) continue;
        if (count++ < 8) add('overlap', 'weak', targets[i], `overlaps ${selectorOf(targets[j])} by ${Math.round(share * 100)}%`);
      }
    }
    more('overlap', 'weak', count - 8, 'overlapping interactive control pairs');
  });

  safe('images', () => {
    for (const img of document.images) {
      if (!isVisible(img)) continue;
      examined.images += 1;
      if (img.complete && img.naturalWidth === 0) add('brokenImage', 'broken', img, `broken image (${(img.currentSrc || img.src || '').slice(-60)})`);
    }
  });

  safe('canvas', () => {
    const isClippedByAncestor = (el) => {
      for (let node = el.parentElement; node && node !== document.body && node !== document.documentElement; node = node.parentElement) {
        const ps = getComputedStyle(node);
        if (/(hidden|clip)/.test(ps.overflowX)) return true;
      }
      return false;
    };
    for (const canvas of document.querySelectorAll('canvas')) {
      const s = getComputedStyle(canvas);
      if (s.display === 'none') continue;
      examined.canvases += 1;
      const r = canvas.getBoundingClientRect();
      const ratio = canvas.width / Math.max(r.width * dpr, 1);
      const effectiveDpr = canvas.width / Math.max(r.width, 1);
      const pixelArt = /(pixelated|crisp-edges)/.test(s.imageRendering);
      const decorative = Boolean(canvas.closest('[aria-hidden="true"]'));
      if (r.width < 2 || r.height < 2) { add('canvas', 'broken', canvas, 'collapsed to zero size'); continue; }
      if (r.width >= 100 && ratio < 0.85 && !pixelArt) {
        const sev = dpr >= 2.5 && effectiveDpr >= 1.9 ? 'info' : 'broken';
        add('canvas', sev, canvas, `blurry (${canvas.width}px backing for ${Math.round(r.width * dpr)} device px; effective ${effectiveDpr.toFixed(1)}x)`);
      }
      const drift = canvas.width / canvas.height / (r.width / r.height);
      if (canvas.height > 0 && Math.abs(drift - 1) > 0.03) add('canvas', 'broken', canvas, `stretched (aspect ${(canvas.width / canvas.height).toFixed(2)} vs ${(r.width / r.height).toFixed(2)})`);
      if ((r.right > vw + 1 || r.left < -1) && !(decorative && isClippedByAncestor(canvas))) {
        add('canvas', 'broken', canvas, 'wider than viewport');
      }
    }
  });

  safe('viewportMeta', () => {
    if (!touch) return;
    const meta = document.querySelector('meta[name="viewport"]');
    if (!meta) { findings.push({ check: 'viewportMeta', severity: 'weak', sel: 'head', text: '', detail: 'missing viewport meta tag' }); return; }
    const content = meta.getAttribute('content') || '';
    if (!/width\s*=\s*device-width/.test(content)) findings.push({ check: 'viewportMeta', severity: 'weak', sel: 'head', text: '', detail: `viewport meta missing width=device-width (${content})` });
  });

  return { findings, examined, viewport: { w: vw, h: vh, dpr } };
}

export function collectStrings() {
  const SKIP = new Set(['script', 'style', 'noscript', 'template', 'head']);
  const ATTRS = ['alt', 'title', 'aria-label', 'placeholder'];
  const out = [];
  const push = (t) => { const v = String(t ?? '').replace(/\s+/g, ' ').trim(); if (/\p{L}/u.test(v)) out.push(v); };
  const hidden = (el) => {
    const s = getComputedStyle(el);
    return s.display === 'none' || s.visibility === 'hidden' || s.visibility === 'collapse' || s.contentVisibility === 'hidden';
  };
  let line = '';
  const flush = () => { push(line); line = ''; };
  const walk = (el) => {
    if (SKIP.has(el.localName) || hidden(el)) return;
    const block = !getComputedStyle(el).display.startsWith('inline') && getComputedStyle(el).display !== 'contents';
    if (block) flush();
    for (const a of ATTRS) if (el.hasAttribute(a)) push(el.getAttribute(a));
    if (el.localName === 'br') flush();
    for (const node of el.childNodes) {
      if (node.nodeType === 3) line += node.nodeValue;
      else if (node.nodeType === 1) walk(node);
    }
    if (block) flush();
  };
  if (document.body) walk(document.body);
  flush();
  return out;
}

export async function resolvePlaywright(explicitPath = null) {
  const candidates = [];
  const req = createRequire(import.meta.url);
  if (explicitPath) {
    const resolved = path.resolve(process.cwd(), explicitPath);
    if (fs.existsSync(resolved) && fs.statSync(resolved).isDirectory()) {
      for (const entry of ['index.mjs', 'index.js']) {
        const file = path.join(resolved, entry);
        if (fs.existsSync(file)) candidates.push(file);
      }
    } else {
      candidates.push(resolved);
    }
  }
  for (const name of ['playwright', 'playwright-core']) {
    try { candidates.push(req.resolve(name, { paths: [process.cwd(), path.dirname(new URL(import.meta.url).pathname)] })); } catch { /* ignore */ }
  }
  for (const candidate of candidates) {
    try {
      const mod = await import(pathToFileURL(candidate).href);
      if (mod?.chromium || mod?.default?.chromium) return mod.default ?? mod;
    } catch { /* try next */ }
  }
  throw new Error('Playwright not found. Install playwright (`npm i -D playwright`) or pass --playwright <path/to/playwright>.');
}

async function settleAnimations(page) {
  await page.evaluate((cap) => new Promise((resolve) => {
    const deadline = Date.now() + cap;
    const unfinished = () => document.getAnimations().some((a) => {
      if (a.playState !== 'running' && a.playState !== 'pending') return false;
      const t = a.effect?.getComputedTiming?.();
      return t && Number.isFinite(t.endTime) && t.iterations !== Infinity;
    });
    const poll = () => (unfinished() && Date.now() < deadline ? setTimeout(poll, 40) : resolve());
    poll();
  }), SETTLE_CAP_MS).catch(() => {});
}

const SYSTEM_CHROME_PATHS = [
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
];

async function launchBrowser(pw, { executablePath = null, channel = null } = {}) {
  const launchOpts = { headless: true };
  if (executablePath) launchOpts.executablePath = executablePath;
  if (channel) launchOpts.channel = channel;
  try {
    return await pw.chromium.launch(launchOpts);
  } catch (error) {
    if (executablePath || channel) throw error;
    const found = SYSTEM_CHROME_PATHS.find((p) => fs.existsSync(p));
    if (!found) throw error;
    return await pw.chromium.launch({ headless: true, executablePath: found });
  }
}

export async function auditUrl(target, {
  matrix = 'standard',
  viewports = null,
  playwrightPath = null,
  executablePath = null,
  channel = null,
  minTap = 40,
  minFont = 11,
  timeoutMs = 30000,
} = {}) {
  const url = resolveTarget(target);
  const vps = viewports ? parseViewports(viewports) : viewportsFor(matrix);
  const pw = await resolvePlaywright(playwrightPath);
  const browser = await launchBrowser(pw, { executablePath, channel });
  const results = [];
  const totals = { broken: 0, weak: 0, info: 0 };

  try {
    for (const vp of vps) {
      const context = await browser.newContext({
        viewport: { width: vp.w, height: vp.h },
        deviceScaleFactor: vp.dpr,
        hasTouch: Boolean(vp.touch),
        isMobile: Boolean(vp.touch && vp.w < 700),
      });
      const page = await context.newPage();
      const runtimeFindings = [];
      page.on('pageerror', (err) => runtimeFindings.push({ check: 'pageerror', severity: 'broken', sel: '', text: '', detail: err.message }));
      page.on('console', (msg) => {
        if (msg.type() === 'error') runtimeFindings.push({ check: 'consoleError', severity: 'broken', sel: '', text: '', detail: msg.text().slice(0, 200) });
      });
      page.on('response', (res) => {
        if (res.status() >= 400) runtimeFindings.push({ check: 'httpError', severity: 'broken', sel: '', text: '', detail: `HTTP ${res.status()} ${res.url().slice(-80)}` });
      });

      await page.goto(url, { waitUntil: 'networkidle', timeout: timeoutMs }).catch(() => page.goto(url, { waitUntil: 'load', timeout: timeoutMs }));
      await settleAnimations(page);
      const measured = await page.evaluate(collectChecks, { touch: Boolean(vp.touch), minTap, minFont, deviceWidth: vp.w });
      const findings = [...runtimeFindings, ...measured.findings].sort((a, b) => (SEVERITY_ORDER[a.severity] ?? 9) - (SEVERITY_ORDER[b.severity] ?? 9));
      for (const f of findings) totals[f.severity] = (totals[f.severity] ?? 0) + (f.count ?? 1);
      results.push({ name: vp.name, viewport: measured.viewport, examined: measured.examined, findings });
      await context.close();
    }
  } finally {
    await browser.close();
  }

  return { target: url, matrix: viewports ? 'custom' : matrix, totals, viewports: results };
}

export function formatAuditReport(report) {
  const out = [
    `target    ${report.target}`,
    `matrix    ${report.matrix} (${report.viewports.length} viewports)`,
    `totals    ${report.totals.broken} broken, ${report.totals.weak} weak, ${report.totals.info} info`,
  ];
  for (const vp of report.viewports) {
    if (!vp.findings.length) {
      out.push(`  pass  ${vp.name} (${vp.viewport.w}x${vp.viewport.h}@${vp.viewport.dpr}x, ${vp.examined.elements} elements)`);
      continue;
    }
    out.push(`  FIND  ${vp.name} (${vp.viewport.w}x${vp.viewport.h}@${vp.viewport.dpr}x, ${vp.findings.length} findings):`);
    for (const f of vp.findings) {
      out.push(`    [${f.severity}] ${f.check}${f.sel ? ` (${f.sel})` : ''}: ${f.detail}`);
    }
  }
  return out.join('\n');
}

if (process.argv[1] && pathToFileURL(path.resolve(process.argv[1])).href === import.meta.url) {
  const args = process.argv.slice(2);
  let target = null;
  const opts = { matrix: 'standard', viewports: null, playwrightPath: null, executablePath: null, channel: null, minTap: 40, minFont: 11, json: false };
  try {
    for (let i = 0; i < args.length; i += 1) {
      const a = args[i];
      if (a === '--matrix') opts.matrix = args[++i];
      else if (a === '--viewports') opts.viewports = args[++i];
      else if (a === '--playwright') opts.playwrightPath = args[++i];
      else if (a === '--executable-path') opts.executablePath = args[++i];
      else if (a === '--channel') opts.channel = args[++i];
      else if (a === '--min-tap') opts.minTap = Number(args[++i]);
      else if (a === '--min-font') opts.minFont = Number(args[++i]);
      else if (a === '--json') opts.json = true;
      else if (a === '--help' || a === '-h') {
        console.log('Usage: node dom-audit.mjs <url-or-file> [--matrix standard|all|phone|tablet|desktop] [--viewports WxH@DPR,...] [--playwright <path>] [--executable-path <chrome>] [--channel chrome] [--json]');
        process.exit(0);
      } else if (!a.startsWith('-') && !target) target = a;
      else throw new Error(`Unknown argument: ${a}`);
    }
    if (!target) throw new Error('Target URL or HTML file is required.');
    const report = await auditUrl(target, opts);
    if (opts.json) console.log(JSON.stringify(report, null, 2));
    else console.log(formatAuditReport(report));
    process.exitCode = report.totals.broken > 0 ? 1 : 0;
  } catch (error) {
    console.error(error instanceof Error ? error.message : String(error));
    process.exit(2);
  }
}
