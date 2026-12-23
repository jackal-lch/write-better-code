// Explicit-state property checker (Engine v2, standalone ESM library).
// Ported and modularized from DeadInternetStudios/100x-engineer-skill (MIT, v0.1.10).
// Explores reachable states of a small model calling the project's real pure functions,
// checking invariants, guards, postconditions, purity, deadlocks, action coverage,
// boundary value probes (values:), postcondition field pinning (pinned:), and Tarjan-SCC liveness.

export const ENGINE_VERSION = 2;

const REFUSALS = ['either', 'throw', 'unchanged'];
const POOL = 8;

const why = (error) => (error instanceof Error ? error.message : String(error));
const say = (value) => {
  const text = JSON.stringify(value) ?? String(value);
  return text.length > 150 ? `${text.slice(0, 147)}...` : text;
};
const labelOf = (action, param) => (param === undefined ? action.name : `${action.name}(${JSON.stringify(param)})`);
const english = (list) => (list.length < 2 ? list.join('') : `${list.slice(0, -1).join(', ')} and ${list.at(-1)}`);
const verdict = (value) => (value === true || value === undefined ? null : typeof value === 'string' ? value : 'it is false');
const thrown = (error) => `it threw: ${why(error)}`;
const reasoned = (value) => typeof value === 'string' && value.trim().length >= 12;

function parseLimit(name, raw, fallback, least, { whole = true, allowInfinity = false } = {}) {
  if (raw === undefined) return { value: fallback };
  const value = typeof raw === 'number' ? raw : Number(raw);
  if (allowInfinity && value === Infinity) return { value: Infinity };
  const validText = typeof raw === 'number' || String(raw).trim() !== '';
  const validKind = whole ? Number.isInteger(value) : Number.isFinite(value);
  if (validText && validKind && value >= least) return { value };
  return { error: `${name} is ${whole ? 'a whole number' : 'a number'} from ${least}, and it is ${JSON.stringify(raw)}` };
}

class ModelReadError extends Error {
  constructor(problems) {
    super(problems.join('\n'));
    this.problems = problems;
  }
}

function canonicalize(value) {
  try {
    return JSON.stringify(value, (_key, item) => (
      item && typeof item === 'object' && !Array.isArray(item)
        ? Object.fromEntries(Object.keys(item).sort().map((name) => [name, item[name]]))
        : item
    ));
  } catch (error) {
    throw new ModelReadError([`a state or a value is not plain JSON data, and states are compared as text: ${why(error)}`]);
  }
}

function firstBad(post, ...args) {
  for (const clause of [post ?? []].flat()) {
    let bad;
    try { bad = verdict(clause(...args)); } catch (error) { bad = thrown(error); }
    if (bad) return bad;
  }
  return null;
}

function invariantBad(invariant, state) {
  try { return verdict(invariant.holds(state)); } catch (error) { return thrown(error); }
}

function literalsOf(fn) {
  const found = { numbers: [], words: [] };
  let source;
  try { source = String(fn); } catch { return found; }
  for (const match of source.matchAll(/(?<![\w.$])\d+(?:\.\d+)?(?:[eE][+-]?\d+)?(?![\w$])/g)) found.numbers.push(Number(match[0]));
  for (const match of source.matchAll(/'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)"/g)) found.words.push(match[1] ?? match[2]);
  return found;
}

function namedBy(functions) {
  const named = { numbers: new Set(), words: new Set() };
  for (const fn of functions) {
    const found = literalsOf(fn);
    for (const number of found.numbers) named.numbers.add(number);
    for (const word of found.words) named.words.add(word);
  }
  return named;
}

export function checkModel(model, options = {}) {
  const settingProblems = [];
  const take = (name, raw, fallback, least, cfg) => {
    const parsed = parseLimit(name, raw, fallback, least, cfg);
    if (parsed.error) settingProblems.push(parsed.error);
    return parsed.value ?? fallback;
  };

  const MAX_STATES = take('MAX_STATES', options.maxStates, 200000, 1);
  const MAX_DEPTH = take('MAX_DEPTH', options.maxDepth, Infinity, 0, { allowInfinity: true });
  const MAX_PINS = take('MAX_PINS', options.maxPins, 2000, 1);
  const MAX_OFF_MODEL = take('MAX_OFF_MODEL', options.maxOffModel, 2000, 1);
  const PROGRESS_SECONDS = take('PROGRESS_SECONDS', options.progressSeconds, 0, 0, { whole: false });
  const onProgress = options.onProgress ?? (() => {});

  if (settingProblems.length) {
    return { ok: false, exitCode: 2, stage: 'settings', problems: settingProblems };
  }

  const problems = [];
  if (!model || typeof model !== 'object') problems.push('model must be an object');
  else {
    if (typeof model.init !== 'function') problems.push('model.init must be a function');
    if (!Array.isArray(model.actions) || model.actions.length === 0) problems.push('model.actions must be a non-empty array');
    if (model.refuses !== undefined && !REFUSALS.includes(model.refuses)) {
      problems.push(`refuses on the model is 'throw', 'unchanged' or 'either', and it is ${say(model.refuses)}`);
    }
    if (model.pinned !== undefined && !reasoned(model.pinned)) {
      problems.push('pinned on the model takes a sentence (>=12 chars) that says why the changed fields are not asked about');
    }
    for (const action of model.actions ?? []) {
      const at = `the step ${action?.name ?? '(unnamed)'}: `;
      if (!action?.name) problems.push(`${at}name is required`);
      if (typeof action?.pre !== 'function') problems.push(`${at}pre must be a function`);
      if (typeof action?.apply !== 'function') problems.push(`${at}apply must be a function`);
      if (![undefined, true, false, ...REFUSALS].includes(action?.refuses)) {
        problems.push(`${at}refuses is 'throw', 'unchanged', 'either' or false, and it is ${say(action.refuses)}`);
      }
      if (action?.leavesOut !== undefined && !reasoned(action.leavesOut)) {
        problems.push(`${at}leavesOut takes a sentence (>=12 chars) that says why the values are left out`);
      }
      if (action?.pinned !== undefined && !reasoned(action.pinned)) {
        problems.push(`${at}pinned takes a sentence (>=12 chars) that says why the changed fields are not asked about`);
      }
      if (action?.free !== undefined && (!action.free || typeof action.free !== 'object' || Array.isArray(action.free) || !Object.values(action.free).every(reasoned))) {
        problems.push(`${at}free is { field: 'why' }, a sentence (>=12 chars) for each field`);
      }
    }
  }
  if (problems.length) {
    return { ok: false, exitCode: 2, stage: 'model', problems };
  }

  const refusalOf = (action) => {
    const style = action.refuses ?? model.refuses ?? 'either';
    return style === true ? 'either' : style;
  };

  try {
    const startedAt = Date.now();
    let lastSaid = startedAt;
    const progress = (what) => {
      if (!PROGRESS_SECONDS) return;
      const now = Date.now();
      if (now - lastSaid < PROGRESS_SECONDS * 1000) return;
      lastSaid = now;
      onProgress(`still going after ${Math.round((now - startedAt) / 1000)} s: ${what()}`);
    };

    const keys = [];
    const states = [];
    const depths = [];
    const out = [];
    const parent = [];
    const off = [];
    const seen = new Map();
    let truncated = false;
    const stoppedBy = new Set();
    let offCount = 0;
    let transitions = 0;

    const results = new Map();
    const register = (name) => {
      if (!results.has(name)) results.set(name, { ok: true, more: 0, count: 0 });
      return results.get(name);
    };
    const pathTo = (index) => {
      const labels = [];
      for (let at = index; parent[at]; at = parent[at][0]) labels.unshift(parent[at][1]);
      return labels;
    };
    const fail = (name, message, at, extra) => {
      const entry = register(name);
      if (!entry.ok) { entry.more += 1; return; }
      entry.ok = false;
      entry.message = message;
      entry.labels = at === null ? [] : [...pathTo(at), ...(extra ? [extra] : [])];
      entry.at = at;
    };

    const discover = (state, from, label) => {
      const key = canonicalize(state);
      const known = seen.get(key);
      if (known !== undefined) return known;
      const outside = (typeof label === 'string' && label.startsWith('!')) || (from !== null && off[from]);
      if (outside && offCount >= MAX_OFF_MODEL) { truncated = true; stoppedBy.add('off-model'); return -1; }
      if (states.length >= MAX_STATES) { truncated = true; stoppedBy.add('states'); return -1; }
      const index = states.length;
      seen.set(key, index);
      keys.push(key);
      states.push(state);
      depths.push(from === null ? 0 : depths[from] + 1);
      out.push([]);
      off.push(outside);
      if (outside) offCount += 1;
      parent.push(from === null ? null : [from, label]);
      return index;
    };

    let initial;
    try { initial = model.init(); } catch (error) { throw new ModelReadError([`init threw: ${why(error)}`]); }
    const startStates = Array.isArray(initial) ? initial : [initial];
    for (const state of startStates) discover(state, null, null);

    const fielded = startStates.every((state) => Boolean(state) && typeof state === 'object' && !Array.isArray(state));
    const isState = (value) => value !== undefined && (!fielded || (value !== null && typeof value === 'object' && !Array.isArray(value)));

    for (const invariant of model.invariants ?? []) register(`inv:${invariant.name}`);
    for (const action of model.actions) {
      register(`guard:${action.name}`);
      register(`post:${action.name}`);
      if (fielded) register(`pinned:${action.name}`);
      if (action.params) register(`values:${action.name}`);
    }
    register('pure');
    register('deadlock');
    register('coverage');

    const fired = new Set();
    const terminal = model.terminal ?? (() => false);
    const stops = (state) => {
      try { return Boolean(terminal(state)); } catch (error) { throw new ModelReadError([`terminal threw on ${say(state)}: ${why(error)}`]); }
    };

    const tried = new Map();
    const kept = new Map();
    const noteTried = (action, param, allowed, live) => {
      const book = tried.get(action.name) ?? new Map();
      tried.set(action.name, book);
      const key = canonicalize(param);
      const row = book.get(key) ?? { value: param, allowed: false, refused: false, live: false };
      if (allowed) row.allowed = true;
      else if (live) row.refused = true;
      if (live) row.live = true;
      book.set(key, row);
    };
    const keep = (action, at, param, next) => {
      if (!fielded) return;
      const book = kept.get(action.name) ?? { total: 0, list: [] };
      kept.set(action.name, book);
      book.total += 1;
      if (book.list.length < MAX_PINS) book.list.push({ at, param, next });
    };

    for (let i = 0; i < states.length; i += 1) {
      let state = states[i];
      if ((i & 15) === 0) progress(() => `visited ${i} of ${states.length} states, ${transitions} transitions`);
      for (const invariant of model.invariants ?? []) {
        const entry = register(`inv:${invariant.name}`);
        entry.count += 1;
        const bad = invariantBad(invariant, state);
        if (bad) fail(`inv:${invariant.name}`, bad, i);
      }
      if (depths[i] >= MAX_DEPTH) { truncated = true; stoppedBy.add('depth'); continue; }
      let enabledCount = 0;
      for (const action of model.actions) {
        const guard = register(`guard:${action.name}`);
        let list = [undefined];
        if (action.params) {
          try { list = action.params(state); } catch (error) { throw new ModelReadError([`the step ${action.name}: params threw on ${say(state)}: ${why(error)}`]); }
          if (!Array.isArray(list)) throw new ModelReadError([`the step ${action.name}: params must return a list, got ${say(list)}`]);
        }
        const answers = list.map((param) => {
          try { return Boolean(action.pre(state, param)); } catch (error) {
            throw new ModelReadError([`the step ${action.name}: pre threw on ${say(state)}${param === undefined ? '' : ` with ${say(param)}`}: ${why(error)}`]);
          }
        });
        const live = answers.some(Boolean);
        for (const [at, param] of list.entries()) {
          const label = labelOf(action, param);
          const allowed = answers[at];
          if (action.params && !off[i]) noteTried(action, param, allowed, live);
          if (allowed) {
            enabledCount += 1;
            let next;
            try { next = action.apply(state, param); } catch (error) {
              fail(`guard:${action.name}`, `the model allows ${label} but the implementation refused it: ${why(error)}`, i, label);
              continue;
            }
            fired.add(action.name);
            if (!isState(next)) {
              fail(`post:${action.name}`, `${label} returned ${say(next)}, which is not a state${fielded ? ' (an object with fields)' : ''}`, i, label);
              continue;
            }
            guard.count += 1;
            if (canonicalize(state) !== keys[i]) {
              fail('pure', `${label} mutated its input state. Return a new state instead`, i, label);
              states[i] = JSON.parse(keys[i]);
              state = states[i];
            }
            const post = register(`post:${action.name}`);
            post.count += 1;
            const bad = firstBad(action.post, state, next, param);
            if (bad) fail(`post:${action.name}`, bad, i, label);
            const target = discover(next, i, label);
            transitions += 1;
            if (target !== -1) out[i].push([label, target]);
            if (!off[i]) keep(action, i, param, next);
          } else if (action.refuses !== false) {
            const style = refusalOf(action);
            let applied = null;
            let raised = false;
            try { applied = action.apply(state, param); } catch { raised = true; }
            if (canonicalize(state) !== keys[i]) {
              fail('pure', `${label} mutated its input state even when refused`, i, label);
              states[i] = JSON.parse(keys[i]);
              state = states[i];
            }
            if (raised) {
              if (style === 'unchanged') fail(`guard:${action.name}`, `the model forbids ${label} and expects the state unchanged, but the implementation threw`, i, label);
              else guard.count += 1;
              continue;
            }
            if (!isState(applied)) {
              fail(`guard:${action.name}`, `the model forbids ${label} but the implementation returned non-state ${say(applied)}`, i, label);
              continue;
            }
            if (canonicalize(applied) === keys[i]) {
              if (style === 'throw') fail(`guard:${action.name}`, `the model forbids ${label} and expects an error, but the implementation returned the state unchanged`, i, label);
              else guard.count += 1;
            } else {
              fail(`guard:${action.name}`, `the model forbids ${label} but the implementation accepted it and changed state to ${say(applied)}`, i, label);
              const target = discover(applied, i, `!${label}`);
              transitions += 1;
              if (target !== -1) out[i].push([`!${label}`, target]);
            }
          }
        }
      }
      if (enabledCount === 0 && !stops(state)) {
        fail('deadlock', 'no step is possible and the model does not call this a stopping point', i);
      }
    }

    const exhaustive = !truncated;
    const never = model.actions.filter((action) => !fired.has(action.name) && action.optional !== true).map((action) => action.name);
    if (never.length && exhaustive) {
      fail('coverage', `these steps were never possible in any reachable state: ${never.join(', ')}. Check the model, or mark one optional`, null);
    }

    // values:<step>
    for (const action of model.actions) {
      if (!action.params) continue;
      const entry = register(`values:${action.name}`);
      const rows = [...(tried.get(action.name)?.values() ?? [])];
      if (rows.length === 0) { entry.note = 'no value was tried'; continue; }
      const shown = say(rows.map((row) => row.value));
      if (action.leavesOut !== undefined) {
        entry.note = `tried ${shown}. Some kinds of value are left out on purpose: ${action.leavesOut}`;
        continue;
      }
      const live = rows.filter((row) => row.live);
      if (live.length === 0) {
        entry.note = `tried ${shown}, but in no state could the step run`;
        continue;
      }
      if (live.some((row) => row.allowed && typeof row.value !== 'number')) {
        entry.note = `tried ${shown}. Not all accepted values are numbers, so numeric boundary probes are skipped`;
        continue;
      }
      const numeric = live.filter((row) => typeof row.value === 'number');
      const values = numeric.map((row) => row.value);
      const accepted = numeric.filter((row) => row.allowed).map((row) => row.value);
      const refused = numeric.filter((row) => row.refused).map((row) => row.value);
      const missing = [];
      const deadOnly = [];
      for (const [kind, is] of [
        ['zero', (v) => v === 0],
        ['a negative', (v) => v < 0],
        ['a fraction', (v) => Number.isFinite(v) && !Number.isInteger(v)],
      ]) {
        if (values.some(is)) continue;
        missing.push(kind);
        if (rows.some((row) => !row.live && typeof row.value === 'number' && is(row.value))) deadOnly.push(kind);
      }
      if (accepted.length) {
        const least = Math.min(...accepted);
        const most = Math.max(...accepted);
        if (!refused.some((v) => v > most)) missing.push(`a value above ${most}`);
        if (!refused.some((v) => v < least)) missing.push(`a value below ${least}`);
      }
      if (missing.length) {
        const only = deadOnly.length ? ` where the step can run (${english(deadOnly)} only tried in states where pre refuses every value)` : '';
        fail(`values:${action.name}`, `${action.name} was tried with ${shown} and is missing ${english(missing)}${only}. Add the values to params or explain why with leavesOut`, null);
      } else {
        entry.note = `tried ${shown}`;
      }
    }

    // pinned:<step>
    const pool = new Map();
    const poolCut = new Set();
    if (fielded) {
      for (const [at, state] of states.entries()) {
        if (off[at]) continue;
        for (const [field, value] of Object.entries(state)) {
          const book = pool.get(field) ?? new Map();
          pool.set(field, book);
          const key = canonicalize(value);
          if (book.size < POOL) book.set(key, value);
          else if (!book.has(key)) poolCut.add(field);
        }
      }
      const invariantNames = namedBy((model.invariants ?? []).map((inv) => inv.holds));
      const others = (field, actual, named) => {
        const list = new Map(pool.get(field) ?? []);
        const add = (value) => list.set(canonicalize(value), value);
        if (typeof actual === 'number' && Number.isFinite(actual)) {
          add(actual + 1);
          add(actual - 1);
          for (const n of named.numbers) add(n);
          for (const n of invariantNames.numbers) add(n);
        }
        if (typeof actual === 'string') {
          for (const w of named.words) add(w);
          for (const w of invariantNames.words) add(w);
        }
        list.delete(canonicalize(actual));
        return [...list.values()];
      };
      const noticed = (action, before, after, param) => (
        Boolean(firstBad(action.post, before, after, param))
        || (model.invariants ?? []).some((inv) => Boolean(invariantBad(inv, after)))
      );

      for (const action of model.actions) {
        const entry = register(`pinned:${action.name}`);
        const reason = action.pinned ?? model.pinned;
        if (reason !== undefined) { entry.note = `left out on purpose: ${reason}`; continue; }
        const book = kept.get(action.name);
        if (!book) { entry.note = 'the step never ran, so no field was asked about'; continue; }
        const free = action.free ?? {};
        const named = namedBy([action.post ?? []].flat());
        const asked = new Set();
        const loose = new Map();
        let rejected = 0;
        let most = 0;
        for (const { at, param, next } of book.list) {
          const before = states[at];
          if (noticed(action, before, next, param)) { rejected += 1; continue; }
          for (const field of new Set([...Object.keys(before), ...Object.keys(next)])) {
            if (canonicalize(before[field]) === canonicalize(next[field]) || Object.hasOwn(free, field)) continue;
            asked.add(field);
            if (loose.has(field)) continue;
            const alternatives = others(field, next[field], named);
            most = Math.max(most, alternatives.length);
            for (const other of alternatives) {
              if (!noticed(action, before, { ...next, [field]: structuredClone(other) }, param)) {
                loose.set(field, { at, label: labelOf(action, param), was: next[field], other });
                break;
              }
            }
          }
        }
        if (loose.size) {
          const found = [...loose];
          const shown = found.slice(0, 3);
          const names = english(shown.map(([field]) => field)) + (found.length > 3 ? ` and ${found.length - 3} more` : '');
          const detail = shown.map(([field, at]) => `after ${at.label} ${field} is ${say(at.was)} and ${say(at.other)} would pass too`).join('; ');
          fail(`pinned:${action.name}`, `nothing pins ${names} after ${action.name}: ${detail}. Add a postcondition clause, mark under free, or set pinned with a reason`, shown[0][1].at, shown[0][1].label);
        } else {
          const where = book.total > book.list.length ? ` on ${book.list.length} of ${book.total} transitions` : '';
          const cut = [...asked].filter((field) => poolCut.has(field));
          const sampleNote = `. Asked against up to ${most} alternative values (sampled, not a proof)${cut.length ? `, pool capped at ${POOL} for ${english(cut)}` : ''}`;
          entry.note = asked.size
            ? `${[...asked].join(', ')} pinned${where}${sampleNote}`
            : rejected ? 'every transition was already rejected by post/invariant' : 'the step changes no field';
        }
      }
    }

    // Tarjan SCC liveness
    const components = (allowed) => {
      const index = new Array(states.length).fill(-1);
      const low = new Array(states.length).fill(0);
      const onStack = new Array(states.length).fill(false);
      const comp = new Array(states.length).fill(-1);
      const stack = [];
      const comps = [];
      let counter = 0;
      for (let root = 0; root < states.length; root += 1) {
        if (!allowed(root) || index[root] !== -1) continue;
        index[root] = low[root] = counter++;
        stack.push(root);
        onStack[root] = true;
        const work = [[root, 0]];
        while (work.length) {
          const frame = work[work.length - 1];
          const v = frame[0];
          if (frame[1] < out[v].length) {
            const w = out[v][frame[1]++][1];
            if (!allowed(w)) continue;
            if (index[w] === -1) {
              index[w] = low[w] = counter++;
              stack.push(w);
              onStack[w] = true;
              work.push([w, 0]);
            } else if (onStack[w]) {
              low[v] = Math.min(low[v], index[w]);
            }
          } else {
            work.pop();
            if (work.length) {
              const u = work[work.length - 1][0];
              low[u] = Math.min(low[u], low[v]);
            }
            if (low[v] === index[v]) {
              const members = [];
              let w;
              do {
                w = stack.pop();
                onStack[w] = false;
                comp[w] = comps.length;
                members.push(w);
              } while (w !== v);
              comps.push(members);
            }
          }
        }
      }
      return { comp, comps };
    };

    const reverse = states.map(() => []);
    states.forEach((_, i) => { for (const [, j] of out[i]) if (j >= 0) reverse[j].push(i); });
    let fullGraph = null;

    for (const property of model.liveness ?? []) {
      const name = `live:${property.name}`;
      const entry = register(name);
      if (!exhaustive) {
        entry.ok = false;
        entry.message = 'not decided because exploration stopped at a bound';
        entry.labels = [];
        continue;
      }
      const asked = (which, state) => {
        try { return Boolean(property[which](state)); } catch (error) {
          throw new ModelReadError([`liveness ${property.name}: ${which} threw on ${say(state)}: ${why(error)}`]);
        }
      };
      const goal = states.map((s) => asked('to', s));
      const from = states.map((s) => asked('from', s));
      const starts = from.map((isFrom, i) => isFrom && !goal[i]);
      const count = from.filter(Boolean).length;
      entry.count = count;
      if (count === 0) {
        entry.ok = false;
        entry.message = 'vacuous: no reachable state satisfies from';
        entry.labels = [];
        continue;
      }
      const seeds = new Set();
      if ((property.fairness ?? 'strong') === 'strong') {
        fullGraph ??= components(() => true);
        fullGraph.comps.forEach((members, id) => {
          const closed = members.every((v) => out[v].every(([, w]) => fullGraph.comp[w] === id));
          if (closed && members.every((v) => !goal[v])) for (const v of members) seeds.add(v);
        });
      } else {
        const { comps } = components((v) => !goal[v]);
        comps.forEach((members) => {
          const loops = members.length > 1 || out[members[0]].some(([, w]) => w === members[0]);
          if (loops) for (const v of members) seeds.add(v);
        });
        states.forEach((_, v) => { if (!goal[v] && out[v].length === 0) seeds.add(v); });
      }
      const doomed = new Set(seeds);
      const queue = [...seeds];
      while (queue.length) {
        const v = queue.shift();
        for (const u of reverse[v]) if (!goal[u] && !doomed.has(u)) { doomed.add(u); queue.push(u); }
      }
      const bad = starts.findIndex((isStart, i) => isStart && doomed.has(i));
      if (bad === -1) continue;
      const via = new Map([[bad, null]]);
      const walk = [bad];
      let trapped = seeds.has(bad) ? bad : -1;
      for (let at = 0; at < walk.length && trapped === -1; at += 1) {
        for (const [label, w] of out[walk[at]]) {
          if (goal[w] || via.has(w)) continue;
          via.set(w, [walk[at], label]);
          walk.push(w);
          if (seeds.has(w)) { trapped = w; break; }
        }
      }
      const tail = [];
      for (let at = trapped; via.get(at); at = via.get(at)[0]) tail.unshift(via.get(at)[1]);
      entry.ok = false;
      entry.message = `from ${say(states[bad])} the run can stay away from to forever, trapped at ${say(states[trapped])}`;
      entry.labels = [...pathTo(bad), ...tail];
    }

    const level = exhaustive ? 'exhaustive' : 'bounded';
    const deepest = depths.reduce((most, depth) => Math.max(most, depth), 0);
    const describe = (name, entry) => {
      if (!entry.ok) {
        const trace = entry.labels?.length ? ` Steps: ${entry.labels.join(', ')}.` : '';
        const more = entry.more ? ` (and ${entry.more} more)` : '';
        return `${entry.message}${more}.${trace}`;
      }
      if (name.startsWith('inv:')) return `${entry.count} states checked, ${level}`;
      if (name.startsWith('guard:')) {
        const style = refusalOf(model.actions.find((a) => `guard:${a.name}` === name));
        const how = style === 'throw' ? ', every refusal an error' : style === 'unchanged' ? ', every refusal unchanged' : '';
        return `${entry.count} enabled and refused cases agree${how}, ${level}`;
      }
      if (name.startsWith('post:')) return `${entry.count} transitions checked, ${level}`;
      if (name.startsWith('values:') || name.startsWith('pinned:')) return entry.note ?? 'ok';
      if (name === 'pure') return 'no apply mutated its input';
      if (name === 'deadlock') return `every state has a step or is terminal, ${level}`;
      if (name === 'coverage') return exhaustive ? `${fired.size} of ${model.actions.length} steps reached` : `${fired.size} of ${model.actions.length} steps reached so far (bounded)`;
      if (name.startsWith('live:')) {
        const fairness = model.liveness.find((p) => `live:${p.name}` === name).fairness ?? 'strong';
        return `holds from ${entry.count} states under ${fairness} fairness, exhaustive`;
      }
      return 'ok';
    };
    const levelOf = (name) => (name.startsWith('live:') ? level : !exhaustive ? 'bounded' : name.startsWith('pinned:') ? 'sampled' : level);
    const checks = [...results].map(([name, entry]) => ({
      name,
      ok: entry.ok,
      level: levelOf(name),
      detail: describe(name, entry),
      ...(entry.ok ? {} : { steps: entry.labels ?? [] }),
    }));

    const optOuts = [];
    if (model.pinned !== undefined) optOuts.push(`model pinned opt-out: ${model.pinned}`);
    for (const action of model.actions) {
      if (action.pinned !== undefined) optOuts.push(`${action.name} pinned opt-out: ${action.pinned}`);
      if (action.leavesOut !== undefined) optOuts.push(`${action.name} leavesOut: ${action.leavesOut}`);
      for (const [field, reason] of Object.entries(action.free ?? {})) optOuts.push(`${action.name}.${field} free: ${reason}`);
      if (action.refuses === false) optOuts.push(`${action.name} refusal check disabled`);
    }

    const ok = checks.every((c) => c.ok);
    return {
      ok,
      exitCode: ok ? 0 : 1,
      model: model.name ?? 'unnamed-model',
      engine: ENGINE_VERSION,
      exhaustive,
      stoppedBy: [...stoppedBy],
      states: states.length,
      transitions,
      depth: deepest,
      limits: { maxStates: MAX_STATES, maxDepth: MAX_DEPTH, maxPins: MAX_PINS, maxOffModel: MAX_OFF_MODEL },
      assumptions: [...(model.assumptions ?? []), ...optOuts],
      checks,
    };
  } catch (error) {
    if (error instanceof ModelReadError) {
      return { ok: false, exitCode: 2, stage: 'model', problems: error.problems };
    }
    throw error;
  }
}

export function formatReport(result) {
  if (result.exitCode === 2) {
    const heading = result.stage === 'settings' ? 'The settings cannot be read.' : 'The model cannot be read.';
    return [heading, ...(result.problems ?? []).map((p) => `  ${p}`)].join('\n');
  }
  const lines = [
    `Model ${result.model}. ${result.states} states, ${result.transitions} transitions, deepest path ${result.depth}.`,
  ];
  if (result.exhaustive) {
    lines.push('Exhaustive. Every reachable state was visited, so a pass holds for this model and these bounds.');
  } else {
    lines.push(`BOUNDED (stopped by: ${result.stoppedBy.join(', ') || 'limit'}). A pass means nothing failed in what was visited, not a proof.`);
  }
  for (const line of result.assumptions ?? []) lines.push(`  assumes ${line}`);
  for (const check of result.checks ?? []) lines.push(`${check.ok ? 'pass' : 'FAIL'}  ${check.name}. ${check.detail}`);
  return lines.join('\n');
}
