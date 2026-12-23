#!/usr/bin/env node
// Standalone zero-dependency JS/TS single-edit mutation tester (library + CLI).
// Ported and decoupled from DeadInternetStudios/100x-engineer-skill (MIT, v0.1.10).
//
// Usage:
//   node mutate.mjs --cmd "<test command>" --file <relpath> [--file <relpath2>]
//                   [--lines from-to] [--edits <edits.json>] [--cwd <dir>]
//                   [--max 300] [--seed 1] [--jobs 1] [--timeout <sec>] [--min <pct>]
//                   [--keep] [--json] [--quiet]

import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

export const JS_FILE = /\.(?:mjs|cjs|js|jsx|ts|tsx)$/i;
const SYNTAX_CHECKED = /\.(?:mjs|cjs|js)$/i;
const BIGGEST_FILE = 400 * 1024;
const SKIP_DIRS = new Set(['node_modules', '.git', '.100x', 'dist', 'build', 'coverage', '.next', 'vendor', '.venv', '.venv-wbc']);
export const DEFAULTS = { max: 300, seed: 1, jobs: 1 };
export const TIMEOUT = { least: 1, most: 600 };

// ---- JS/TS Tokenizer (skips strings, templates, regexes, comments cleanly) ----
const PUNCT = ['>>>=', '...', '===', '!==', '**=', '<<=', '>>=', '>>>', '&&=', '||=', '??=', '=>', '==', '!=', '<=', '>=', '&&', '||', '??', '?.', '++', '--', '+=', '-=', '*=', '/=', '%=', '&=', '|=', '^=', '<<', '>>', '**'];
const KEYWORDS_BEFORE_VALUE = new Set(['return', 'typeof', 'instanceof', 'in', 'of', 'new', 'delete', 'void', 'throw', 'case', 'do', 'else', 'yield', 'await', 'import', 'export', 'default', 'function', 'if', 'while', 'for', 'switch', 'with', 'var', 'let', 'const']);
const REGEX_AFTER = new Set(['(', ',', '=', ':', '[', '!', '&', '|', '?', '{', '}', ';', '+', '-', '*', '%', '<', '>', '~', '^', '=>', '==', '===', '!=', '!==', '&&', '||', '??', '<=', '>=', '+=', '-=', '*=', '/=', '%=', '&&=', '||=', '??=', '&=', '|=', '^=', '**', '**=', '<<', '>>', '>>>', '<<=', '>>=', '>>>=', '...']);
const CONTROL_HEADS = new Set(['if', 'while', 'for', 'with']);
const REGEX_AFTER_CHARS = '(,=:[!&|?{;>';
const NUMBER = /0[xX][0-9a-fA-F_]+n?|0[bB][01_]+n?|0[oO][0-7_]+n?|(?:\d[\d_]*(?:\.[\d_]*)?|\.\d[\d_]*)(?:[eE][+-]?\d+)?n?/y;
const IDENT = /[\p{ID_Start}$_#][\p{ID_Continue}$\u200c\u200d]*/uy;
const SPACE = /\s/;

function skipString(source, at) {
  const quote = source[at];
  let j = at + 1;
  while (j < source.length && source[j] !== quote && source[j] !== '\n') j += source[j] === '\\' ? 2 : 1;
  return Math.min(source[j] === quote ? j + 1 : j, source.length);
}
function skipRegex(source, at) {
  let inClass = false;
  for (let j = at + 1; j < source.length; j += 1) {
    const c = source[j];
    if (c === '\n') return at;
    if (c === '\\') { j += 1; continue; }
    if (inClass) { if (c === ']') inClass = false; continue; }
    if (c === '[') inClass = true;
    else if (c === '/') { let end = j + 1; while (/[a-z]/i.test(source[end] ?? '')) end += 1; return end; }
  }
  return at;
}
function skipBraces(source, at) {
  let depth = 0;
  let j = at;
  let last = '';
  while (j < source.length) {
    const c = source[j];
    if (c === "'" || c === '"') { j = skipString(source, j); last = c; continue; }
    if (c === '`') { j = skipTemplate(source, j); last = c; continue; }
    if (c === '/' && source[j + 1] === '/') { while (j < source.length && source[j] !== '\n') j += 1; continue; }
    if (c === '/' && source[j + 1] === '*') { const end = source.indexOf('*/', j + 2); j = end === -1 ? source.length : end + 2; continue; }
    if (c === '/' && (last === '' || REGEX_AFTER_CHARS.includes(last))) {
      const end = skipRegex(source, j);
      if (end > j) { j = end; last = ')'; continue; }
    }
    if (c === '{') depth += 1;
    else if (c === '}') { depth -= 1; if (depth === 0) return j + 1; }
    if (!SPACE.test(c)) last = c;
    j += 1;
  }
  return source.length;
}
function skipTemplate(source, at) {
  let j = at + 1;
  while (j < source.length) {
    const c = source[j];
    if (c === '\\') { j += 2; continue; }
    if (c === '`') return j + 1;
    if (c === '$' && source[j + 1] === '{') { j = skipBraces(source, j + 1); continue; }
    j += 1;
  }
  return source.length;
}

export function tokenize(source) {
  const tokens = [];
  const push = (type, start, end) => tokens.push({ type, text: source.slice(start, end), start, end });
  const heads = [];
  const isHead = () => {
    let k = tokens.length - 2;
    if (tokens[k]?.text === 'await' && tokens[k - 1]?.text === 'for') k -= 1;
    return tokens[k]?.type === 'ident' && CONTROL_HEADS.has(tokens[k].text)
      && !(tokens[k - 1]?.type === 'punct' && (tokens[k - 1].text === '.' || tokens[k - 1].text === '?.'));
  };
  let i = source.startsWith('#!') ? source.indexOf('\n') : 0;
  if (i === -1) i = source.length;
  while (i < source.length) {
    const c = source[i];
    if (SPACE.test(c)) { i += 1; continue; }
    if (c === '/' && source[i + 1] === '/') { while (i < source.length && source[i] !== '\n') i += 1; continue; }
    if (c === '/' && source[i + 1] === '*') { const end = source.indexOf('*/', i + 2); i = end === -1 ? source.length : end + 2; continue; }
    if (c === "'" || c === '"') { const end = skipString(source, i); push('string', i, end); i = end; continue; }
    if (c === '`') { const end = skipTemplate(source, i); push('template', i, end); i = end; continue; }
    if (/[0-9]/.test(c) || (c === '.' && /[0-9]/.test(source[i + 1] ?? ''))) {
      NUMBER.lastIndex = i;
      const found = NUMBER.exec(source);
      if (found) { push('number', i, i + found[0].length); i += found[0].length; continue; }
    }
    IDENT.lastIndex = i;
    const word = IDENT.exec(source);
    if (word) { push('ident', i, i + word[0].length); i += word[0].length; continue; }
    if (c === '/') {
      const before = tokens[tokens.length - 1];
      const regexHere = !before
        || (before.type === 'punct' && (REGEX_AFTER.has(before.text) || before.head === true))
        || (before.type === 'ident' && KEYWORDS_BEFORE_VALUE.has(before.text));
      const end = regexHere ? skipRegex(source, i) : i;
      if (end > i) { push('regex', i, end); i = end; continue; }
    }
    const long = PUNCT.find((punct) => source.startsWith(punct, i));
    const text = long ?? c;
    push('punct', i, i + text.length);
    if (text === '(') heads.push(isHead());
    else if (text === ')') tokens[tokens.length - 1].head = heads.pop() ?? false;
    i += text.length;
  }
  return tokens;
}

const lineStarts = (source) => {
  const starts = [0];
  for (let i = 0; i < source.length; i += 1) if (source[i] === '\n') starts.push(i + 1);
  return starts;
};
const lineAt = (starts, offset) => {
  let low = 0;
  let high = starts.length - 1;
  while (low < high) {
    const mid = (low + high + 1) >> 1;
    if (starts[mid] <= offset) low = mid;
    else high = mid - 1;
  }
  return low + 1;
};

const opens = (t) => t?.type === 'punct' && (t.text === '(' || t.text === '[' || t.text === '{');
const closes = (t) => t?.type === 'punct' && (t.text === ')' || t.text === ']' || t.text === '}');
function closer(tokens, index) {
  let depth = 0;
  for (let i = index; i < tokens.length; i += 1) {
    if (opens(tokens[i])) depth += 1;
    else if (closes(tokens[i])) { depth -= 1; if (depth === 0) return i; }
  }
  return -1;
}

function firstParameter(tokens, index) {
  let depth = 0;
  for (let j = index - 1; j >= 0; j -= 1) {
    const token = tokens[j];
    if (closes(token) && token.text === '}') { depth += 1; continue; }
    if (!(opens(token) && token.text === '{')) continue;
    if (depth > 0) { depth -= 1; continue; }
    const before = tokens[j - 1];
    if (before?.type === 'punct' && before.text === ')') {
      let nest = 0;
      let listOpen = -1;
      for (let k = j - 1; k >= 0; k -= 1) {
        if (closes(tokens[k])) nest += 1;
        else if (opens(tokens[k])) { nest -= 1; if (nest === 0) { listOpen = k; break; } }
      }
      const head = tokens[listOpen - 1];
      if (listOpen === -1 || (head?.type === 'ident' && ['if', 'for', 'while', 'switch', 'catch', 'with'].includes(head.text))) continue;
      const first = tokens[listOpen + 1];
      return first?.type === 'ident' && !KEYWORDS_BEFORE_VALUE.has(first.text) ? first.text : null;
    }
    if (before?.type === 'punct' && before.text === '=>') {
      const params = tokens[j - 2];
      if (params?.type === 'ident') return params.text;
      if (params?.type === 'punct' && params.text === ')') {
        let nest = 0;
        for (let k = j - 2; k >= 0; k -= 1) {
          if (closes(tokens[k])) nest += 1;
          else if (opens(tokens[k])) { nest -= 1; if (nest === 0) { const first = tokens[k + 1]; return first?.type === 'ident' ? first.text : null; } }
        }
      }
      return null;
    }
  }
  return null;
}

const COMPARE = { '<': '<=', '<=': '<', '>': '>=', '>=': '>', '===': '!==', '!==': '===', '==': '!=', '!=': '==' };
const LOGIC = { '&&': '||', '||': '&&' };
const ARITHMETIC = { '+': '-', '-': '+', '*': '/', '/': '*', '%': '*' };
const WORDLIKE = /^[\w-]+$/;
const endsOperand = (t) => t && (
  ['number', 'string', 'template', 'regex'].includes(t.type)
  || (t.type === 'ident' && !KEYWORDS_BEFORE_VALUE.has(t.text))
  || (t.type === 'punct' && (t.text === ')' || t.text === ']'))
);

const clip = (text, size = 100) => {
  const one = String(text).replace(/\s+/g, ' ').trim();
  if (one.length <= size) return one;
  const cut = one.slice(0, size - 3);
  const lastSpace = cut.lastIndexOf(' ');
  const atSpace = lastSpace < 0 ? cut : cut.slice(0, lastSpace);
  return `${atSpace.length >= size / 2 ? atSpace : cut}...`;
};

export function sitesOf(source, { file = '', from = 1, to = Infinity } = {}) {
  const tokens = tokenize(source);
  const starts = lineStarts(source);
  const sites = [];
  const add = (op, start, end, replacement) => {
    const line = lineAt(starts, start);
    if (line < from || line > to || source.slice(start, end) === replacement) return;
    sites.push({ file, op, start, end, from: source.slice(start, end), to: replacement, line, col: start - starts[line - 1] + 1 });
  };
  const inRegion = (token) => { const line = lineAt(starts, token.start); return line >= from && line <= to; };
  const words = [...new Set(
    tokens
      .filter((token) => token.type === 'string' && inRegion(token) && WORDLIKE.test(token.text.slice(1, -1)))
      .map((token) => token.text.slice(1, -1)),
  )];

  tokens.forEach((token, index) => {
    const before = tokens[index - 1];
    const after = tokens[index + 1];
    if (token.type === 'punct') {
      if (COMPARE[token.text]) add('compare', token.start, token.end, COMPARE[token.text]);
      else if (LOGIC[token.text]) add('logic', token.start, token.end, LOGIC[token.text]);
      else if (ARITHMETIC[token.text] && endsOperand(before) && after) add('arithmetic', token.start, token.end, ARITHMETIC[token.text]);
      return;
    }
    if (token.type === 'number') {
      if (/^\d+(?:\.\d+)?$/.test(token.text) && !(before?.type === 'punct' && before.text === '.')) {
        add('number', token.start, token.end, token.text === '0' ? '1' : token.text === '1' ? '0' : String(Number(token.text) + 1));
      }
      return;
    }
    if (token.type === 'string') {
      const content = token.text.slice(1, -1);
      const moduleName = before?.text === 'from' || before?.text === 'import' || (before?.text === '(' && ['require', 'import'].includes(tokens[index - 2]?.text));
      if (WORDLIKE.test(content) && !moduleName) {
        for (const other of words.filter((w) => w !== content).slice(0, 6)) add('word', token.start, token.end, token.text[0] + other + token.text[0]);
      }
      return;
    }
    if (token.type !== 'ident') return;
    if (token.text === 'true' || token.text === 'false') {
      add('boolean', token.start, token.end, token.text === 'true' ? 'false' : 'true');
      return;
    }
    if ((token.text === 'if' || token.text === 'while') && after?.text === '(' && after.type === 'punct') {
      const close = closer(tokens, index + 1);
      if (close === -1 || close === index + 2) return;
      const inner = source.slice(after.end, tokens[close].start);
      for (const value of token.text === 'if' ? ['true', 'false'] : ['false']) {
        if (inner.trim() !== value) add('condition', after.end, tokens[close].start, value);
      }
      const joints = [];
      let depth = 0;
      for (let k = index + 2; k < close; k += 1) {
        const piece = tokens[k];
        if (opens(piece)) depth += 1;
        else if (closes(piece)) depth -= 1;
        else if (depth === 0 && piece.type === 'punct' && ['&&', '||', '??'].includes(piece.text)) joints.push(k);
      }
      if (joints.length && new Set(joints.map((k) => tokens[k].text)).size === 1 && tokens[joints[0]].text !== '??') {
        const startOf = (n) => (n === 0 ? index + 2 : joints[n - 1] + 1);
        const endOf = (n) => (n === joints.length ? close - 1 : joints[n] - 1);
        for (let n = 0; n <= joints.length; n += 1) {
          if (n === 0) add('operand', tokens[startOf(0)].start, tokens[startOf(1)].start, '');
          else add('operand', tokens[endOf(n - 1)].end, tokens[endOf(n)].end, '');
        }
      }
      return;
    }
    if (token.text === 'throw') {
      let depth = 0;
      let end = -1;
      for (let k = index + 1; k < tokens.length; k += 1) {
        const piece = tokens[k];
        if (opens(piece)) depth += 1;
        else if (closes(piece)) { if (depth === 0) { end = tokens[k - 1].end; break; } depth -= 1; }
        else if (depth === 0 && piece.type === 'punct' && piece.text === ';') { end = piece.end; break; }
        else if (depth === 0 && source.slice(token.end, piece.start).includes('\n')) { end = tokens[k - 1].end; break; }
      }
      if (end === -1) end = tokens[tokens.length - 1].end;
      add('throw', token.start, end, ';');
      const param = firstParameter(tokens, index);
      if (param) add('throw', token.start, end, `return ${param};`);
    }
  });
  return sites;
}

export const applySite = (source, site) => source.slice(0, site.start) + site.to + source.slice(site.end);

export function describeSite(site) {
  const edit = site.to === ''
    ? `delete ${clip(site.from)}`
    : site.op === 'throw'
      ? (site.to === ';' ? `delete ${clip(site.from)}` : `${clip(site.from)} becomes ${site.to}`)
      : `${clip(site.from)} becomes ${clip(site.to)}`;
  return `${site.op}: ${edit}`;
}

function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function sampleSites(sites, max, seed = DEFAULTS.seed) {
  if (sites.length <= max) return sites.slice();
  const random = mulberry32(seed);
  const order = sites.map((_, i) => i);
  for (let i = order.length - 1; i > 0; i -= 1) {
    const j = Math.floor(random() * (i + 1));
    [order[i], order[j]] = [order[j], order[i]];
  }
  return order.slice(0, max).sort((a, b) => a - b).map((i) => sites[i]);
}

function walkDir(root, rel, out) {
  const full = rel ? path.join(root, rel) : root;
  for (const name of fs.readdirSync(full).sort()) {
    if (SKIP_DIRS.has(name) || name.startsWith('.')) continue;
    const childRel = rel ? `${rel}/${name}` : name;
    const childFull = path.join(root, childRel);
    let stat;
    try { stat = fs.lstatSync(childFull); } catch { continue; }
    if (stat.isSymbolicLink()) continue;
    if (stat.isFile()) out.push(childRel);
    else if (stat.isDirectory()) walkDir(root, childRel, out);
  }
}

function copyProject(root, dest) {
  const gitList = spawnSync('git', ['ls-files', '-z', '--cached', '--others', '--exclude-standard'], {
    cwd: root,
    encoding: 'utf8',
    maxBuffer: 256 * 1024 * 1024,
  });
  let files = [];
  if (gitList.status === 0) files = gitList.stdout.split('\0').filter(Boolean);
  else walkDir(root, '', files);

  fs.mkdirSync(dest, { recursive: true });
  for (const file of new Set(files)) {
    const from = path.join(root, file);
    let stat;
    try { stat = fs.lstatSync(from); } catch { continue; }
    if (stat.isDirectory() || (stat.isFile() && stat.size > 50 * 1024 * 1024)) continue;
    fs.mkdirSync(path.dirname(path.join(dest, file)), { recursive: true });
    fs.cpSync(from, path.join(dest, file), { dereference: false, verbatimSymlinks: true });
  }
  const modules = path.join(root, 'node_modules');
  if (fs.existsSync(modules) && !fs.existsSync(path.join(dest, 'node_modules'))) {
    fs.symlinkSync(modules, path.join(dest, 'node_modules'), 'junction');
  }
}

const running = new Set();
function killTree(child) {
  try {
    if (process.platform === 'win32') spawnSync('taskkill', ['/pid', String(child.pid), '/T', '/F'], { stdio: 'ignore' });
    else process.kill(-child.pid, 'SIGKILL');
  } catch {
    try { child.kill('SIGKILL'); } catch { /* already gone */ }
  }
}

function cleanEnv() {
  const env = { ...process.env };
  delete env.NODE_TEST_CONTEXT;
  return env;
}

function runShell(cwd, command, timeoutMs) {
  return new Promise((resolve) => {
    const started = Date.now();
    const child = spawn(command, {
      shell: true,
      cwd,
      env: cleanEnv(),
      detached: process.platform !== 'win32',
      stdio: ['ignore', 'pipe', 'pipe'],
    });
    running.add(child);
    let output = '';
    let timedOut = false;
    const take = (data) => { output += data; if (output.length > 4e6) output = output.slice(-2e6); };
    child.stdout.setEncoding('utf8').on('data', take);
    child.stderr.setEncoding('utf8').on('data', take);
    const timer = setTimeout(() => { timedOut = true; killTree(child); }, timeoutMs);
    const done = (status) => {
      clearTimeout(timer);
      running.delete(child);
      resolve({ status, timedOut, output, seconds: (Date.now() - started) / 1000 });
    };
    child.on('error', (error) => { output += String(error.message); done(127); });
    child.on('close', (status) => done(status));
  });
}

function syntaxProblem(file) {
  const result = spawnSync(process.execPath, ['--check', file], { encoding: 'utf8' });
  return result.status === 0 ? null : (result.stderr.split('\n').find((line) => /Error/.test(line)) ?? 'does not parse').trim();
}

export const limitOf = (baselineSeconds, timeoutSec = null) => (
  timeoutSec ?? Math.min(TIMEOUT.most, Math.max(10, Math.ceil(baselineSeconds * 3 + 5)))
);

export const underFloor = (result, min) => (
  min !== null && result.score !== null && result.scoreWithoutTimeouts * 100 < min - 1e-9
);

function readCustomEdits(root, editsFile) {
  let list;
  try { list = JSON.parse(fs.readFileSync(path.resolve(process.cwd(), editsFile), 'utf8')); }
  catch (error) { return { errors: [`cannot read ${editsFile}: ${error.message}`] }; }
  if (!Array.isArray(list) || !list.length) return { errors: [`${editsFile} must be a non-empty JSON array of {file, find, replace, why}`] };
  const errors = [];
  const sites = [];
  list.forEach((edit, idx) => {
    const file = String(edit?.file ?? '').replace(/^\.\//, '');
    const full = path.join(root, file);
    if (!file || !fs.existsSync(full)) { errors.push(`edit ${idx + 1}: file not found (${file})`); return; }
    if (typeof edit.find !== 'string' || !edit.find || typeof edit.replace !== 'string') { errors.push(`edit ${idx + 1}: find and replace must be strings`); return; }
    const source = fs.readFileSync(full, 'utf8');
    const first = source.indexOf(edit.find);
    if (first === -1) { errors.push(`edit ${idx + 1}: text not found in ${file}`); return; }
    if (source.indexOf(edit.find, first + 1) !== -1) { errors.push(`edit ${idx + 1}: text appears more than once in ${file}`); return; }
    const line = source.slice(0, first).split('\n').length;
    sites.push({ file, op: 'edit', start: first, end: first + edit.find.length, from: edit.find, to: edit.replace, line, col: 1, why: typeof edit.why === 'string' ? edit.why : '' });
  });
  return errors.length ? { errors } : { errors: [], sites };
}

function isPassing({ status, timedOut, output }) {
  if (timedOut || status !== 0) return { ok: false, note: timedOut ? 'timed out' : `exit ${status}` };
  if (/^FAIL\s+\S/m.test(output)) return { ok: false, note: 'exit 0 with FAIL line' };
  return { ok: true, note: 'exit 0' };
}

export async function measureMutations({
  cwd = process.cwd(),
  command,
  files = [],
  lines = null,
  editsFile = null,
  max = DEFAULTS.max,
  seed = DEFAULTS.seed,
  jobs = DEFAULTS.jobs,
  timeoutSec = null,
  keep = false,
  onProgress = () => {},
} = {}) {
  const root = path.resolve(cwd);
  if (!command || !String(command).trim()) return { errors: ['--cmd is required'] };

  let all = [];
  let targets = [];
  if (editsFile) {
    const parsed = readCustomEdits(root, editsFile);
    if (parsed.errors.length) return { errors: parsed.errors };
    all = parsed.sites;
    targets = [...new Set(all.map((s) => s.file))];
  } else {
    targets = files.map((f) => f.replace(/^\.\//, ''));
    if (!targets.length) return { errors: ['at least one --file (or --edits) is required'] };
    for (const file of targets) {
      const full = path.join(root, file);
      if (!fs.existsSync(full)) return { errors: [`file does not exist: ${file}`] };
      if (fs.statSync(full).size > BIGGEST_FILE) return { errors: [`file exceeds 400KB limit: ${file}`] };
      all.push(...sitesOf(fs.readFileSync(full, 'utf8'), { file, from: lines?.from ?? 1, to: lines?.to ?? Infinity }));
    }
    if (!all.length) return { errors: [`no mutation sites found in ${targets.join(', ')}${lines ? ` (lines ${lines.from}-${lines.to})` : ''}`] };
  }

  const planted = editsFile ? all.slice(0, 1000) : sampleSites(all, max, seed);
  const sources = new Map(targets.map((file) => [file, fs.readFileSync(path.join(root, file), 'utf8')]));
  const base = fs.mkdtempSync(path.join(fs.realpathSync.native(os.tmpdir()), 'verify-kit-mutate-'));
  const cleanup = () => {
    for (const child of running) killTree(child);
    fs.rmSync(base, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 });
  };
  const interrupted = () => { cleanup(); process.exit(130); };
  process.once('SIGINT', interrupted);
  process.once('SIGTERM', interrupted);

  try {
    const workers = Math.max(1, Math.min(jobs, planted.length));
    const copies = [];
    for (let n = 0; n < workers; n += 1) {
      const copy = path.join(base, `copy-${n}`);
      copyProject(root, copy);
      copies.push(copy);
    }

    const first = await runShell(copies[0], command, (timeoutSec ?? TIMEOUT.most) * 1000);
    const baseline = isPassing(first);
    if (!baseline.ok) {
      return {
        errors: [`baseline command failed (${baseline.note}); fix it before mutating.\n${first.output.trim().split('\n').slice(-8).join('\n')}`],
        ...(keep ? { kept: base } : {}),
      };
    }

    const limitMs = limitOf(first.seconds, timeoutSec) * 1000;
    const parses = new Map(targets.map((f) => [f, SYNTAX_CHECKED.test(f) && syntaxProblem(path.join(copies[0], f)) === null]));
    const queue = planted.map((site, index) => ({ site, index }));
    const results = new Array(planted.length);
    let doneCount = 0;
    let alive = 0;
    const began = Date.now();

    await Promise.all(copies.map(async (copy) => {
      for (let job = queue.shift(); job; job = queue.shift()) {
        const { site, index } = job;
        const target = path.join(copy, site.file);
        const original = sources.get(site.file);
        const item = {
          index,
          file: site.file,
          line: site.line,
          col: site.col,
          op: site.op,
          from: site.from,
          to: site.to,
          label: site.why ? `edit: ${site.why}` : describeSite(site),
          seconds: 0,
          status: 'survived',
          how: '',
        };
        try {
          fs.writeFileSync(target, applySite(original, site));
          const badSyntax = parses.get(site.file) ? syntaxProblem(target) : null;
          if (badSyntax) {
            item.status = 'invalid';
            item.how = badSyntax;
          } else {
            const ran = await runShell(copy, command, limitMs);
            const v = isPassing(ran);
            item.seconds = ran.seconds;
            if (!v.ok) {
              item.status = 'killed';
              item.how = v.note;
              item.timedOut = ran.timedOut;
            }
          }
        } finally {
          fs.writeFileSync(target, original);
        }
        results[index] = item;
        doneCount += 1;
        if (item.status === 'survived') alive += 1;
        onProgress({ done: doneCount, of: planted.length, alive, seconds: (Date.now() - began) / 1000 });
      }
    }));

    const killed = results.filter((r) => r.status === 'killed').length;
    const survived = results.filter((r) => r.status === 'survived').length;
    const invalid = results.filter((r) => r.status === 'invalid').length;
    const timedOut = results.filter((r) => r.timedOut).length;
    const ran = killed + survived;
    return {
      errors: [],
      command,
      files: targets,
      lines,
      seed,
      max: editsFile ? null : max,
      possible: all.length,
      planted: planted.length,
      killed,
      survived,
      invalid,
      timedOut,
      score: ran ? killed / ran : null,
      scoreWithoutTimeouts: ran ? (killed - timedOut) / ran : null,
      baselineSeconds: first.seconds,
      results,
      ...(keep ? { kept: base } : {}),
    };
  } finally {
    process.removeListener('SIGINT', interrupted);
    process.removeListener('SIGTERM', interrupted);
    if (!keep) cleanup();
  }
}

export function formatMutationReport(result) {
  const pct = (v) => `${Math.round(v * 1000) / 10}%`;
  const ran = result.killed + result.survived;
  const out = [
    `command   ${result.command}`,
    `files     ${result.files.join(', ')}${result.lines ? ` (lines ${result.lines.from}-${result.lines.to})` : ''}`,
    `planted   ${result.planted}${result.possible > result.planted ? ` of ${result.possible} (sampled, seed ${result.seed})` : ''}`,
    `killed    ${result.killed}${result.timedOut ? ` (${result.timedOut} timed out)` : ''}`,
    `survived  ${result.survived}`,
    `invalid   ${result.invalid}`,
    result.score === null
      ? 'score     none'
      : `score     ${result.killed}/${ran} (${pct(result.score)})${result.timedOut ? `, excluding timeouts: ${result.killed - result.timedOut}/${ran} (${pct(result.scoreWithoutTimeouts)})` : ''}`,
  ];
  const survivors = result.results.filter((r) => r.status === 'survived');
  if (survivors.length) {
    out.push('', 'survivors:');
    for (const s of survivors) out.push(`  ${s.file}:${s.line}  ${s.label}`);
  }
  if (result.kept) out.push('', `Temp copies kept in ${result.kept}`);
  return out.join('\n');
}

function parseCli(argv) {
  const opts = { files: [], max: DEFAULTS.max, seed: DEFAULTS.seed, jobs: DEFAULTS.jobs, min: null, timeoutSec: null, lines: null, keep: false, json: false, quiet: false, cwd: process.cwd(), command: '', editsFile: null };
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    const next = () => argv[++i];
    if (a === '--cmd') opts.command = next();
    else if (a === '--file') opts.files.push(next());
    else if (a === '--cwd') opts.cwd = next();
    else if (a === '--edits') opts.editsFile = next();
    else if (a === '--max') opts.max = Number(next());
    else if (a === '--seed') opts.seed = Number(next());
    else if (a === '--jobs') opts.jobs = Number(next());
    else if (a === '--timeout') opts.timeoutSec = Number(next());
    else if (a === '--min') opts.min = Number(next());
    else if (a === '--keep') opts.keep = true;
    else if (a === '--json') opts.json = true;
    else if (a === '--quiet') opts.quiet = true;
    else if (a === '--lines') {
      const m = /^(\d+)-(\d+)$/.exec(next() ?? '');
      if (!m || Number(m[1]) < 1 || Number(m[1]) > Number(m[2])) throw new Error('--lines expects FROM-TO (e.g. 10-40)');
      opts.lines = { from: Number(m[1]), to: Number(m[2]) };
    } else if (a === '--help' || a === '-h') {
      console.log('Usage: node mutate.mjs --cmd "<test cmd>" --file <relpath> [--lines a-b] [--max 300] [--seed 1] [--jobs 1] [--min <pct>] [--json]');
      process.exit(0);
    } else {
      throw new Error(`Unknown argument: ${a}`);
    }
  }
  return opts;
}

if (process.argv[1] && pathToFileURL(path.resolve(process.argv[1])).href === import.meta.url) {
  try {
    const opts = parseCli(process.argv.slice(2));
    let lastLog = Date.now();
    const result = await measureMutations({
      ...opts,
      onProgress: ({ done, of, alive, seconds }) => {
        if (opts.quiet || opts.json) return;
        const now = Date.now();
        if (done !== of && now - lastLog < 5000) return;
        lastLog = now;
        process.stderr.write(`  ${done}/${of} defects run, ${alive} alive (${Math.round(seconds)}s)\n`);
      },
    });
    if (result.errors.length) {
      console.error(result.errors.join('\n'));
      process.exit(2);
    }
    if (opts.json) console.log(JSON.stringify(result, null, 2));
    else console.log(formatMutationReport(result));
    process.exitCode = underFloor(result, opts.min) ? 1 : 0;
  } catch (error) {
    console.error(error instanceof Error ? error.message : String(error));
    process.exit(2);
  }
}
