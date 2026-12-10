// formula.mjs: the drive-expression grammar of SCHEMA.md §7 (same as formula.py).
const FUNCS = { min: [2, null], max: [2, null], clamp: [3, 3], abs: [1, 1], smoothstep: [3, 3], step: [2, 2] };
const TOK = /\s*(?:(\d+\.\d*|\.\d+|\d+)|([A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*)|(.))/y;

function tokens(s) {
  const out = [];
  s = s.replace(/\s+$/, '');
  let pos = 0;
  while (pos < s.length) {
    TOK.lastIndex = pos;
    const m = TOK.exec(s);
    if (!m || TOK.lastIndex === pos) break;
    const [, num, name, op] = m;
    if (num !== undefined) out.push(['num', parseFloat(num)]);
    else if (name !== undefined) out.push(['name', name]);
    else if ('+-*/(),'.includes(op)) out.push(['op', op]);
    else throw new Error('unexpected ' + JSON.stringify(op));
    pos = TOK.lastIndex;
  }
  return out;
}

export function parse(s) {
  const t = tokens(s);
  let i = 0;
  const peek = () => (i < t.length ? t[i] : ['end', null]);
  const is = (k, v) => peek()[0] === k && peek()[1] === v;
  const take = (kind, val) => {
    const k = peek();
    if (k[0] !== kind || (val !== undefined && k[1] !== val)) throw new Error('expected ' + (val || kind) + ' at token ' + i);
    i++;
    return k;
  };
  const expr = () => {
    let a = term();
    while (is('op', '+') || is('op', '-')) { const op = take('op')[1]; a = ['bin', op, a, term()]; }
    return a;
  };
  const term = () => {
    let a = factor();
    while (is('op', '*') || is('op', '/')) { const op = take('op')[1]; a = ['bin', op, a, factor()]; }
    return a;
  };
  const factor = () => {
    const k = peek();
    if (is('op', '-')) { take('op'); return ['neg', factor()]; }
    if (is('op', '(')) { take('op'); const a = expr(); take('op', ')'); return a; }
    if (k[0] === 'num') { take('num'); return ['num', k[1]]; }
    if (k[0] === 'name') {
      take('name');
      if (is('op', '(')) {
        if (!(k[1] in FUNCS)) throw new Error('unknown function ' + k[1]);
        take('op');
        const args = [expr()];
        while (is('op', ',')) { take('op'); args.push(expr()); }
        take('op', ')');
        const [lo, hi] = FUNCS[k[1]];
        if (args.length < lo || (hi !== null && args.length > hi)) throw new Error(k[1] + ' takes ' + lo + ' arguments');
        return ['fn', k[1], args];
      }
      if (k[1] in FUNCS) throw new Error(k[1] + ' is a function');
      return ['ch', k[1]];
    }
    throw new Error('unexpected token ' + i);
  };
  if (!t.length) throw new Error('empty');
  const a = expr();
  if (i !== t.length) throw new Error('trailing tokens');
  return a;
}

export function check(s) {
  try { parse(s); return null; } catch (e) { return e.message; }
}

export function evaluate(s, channels) {
  const ev = (n) => {
    switch (n[0]) {
      case 'num': return n[1];
      case 'ch': return +(channels[n[1]] ?? 0);
      case 'neg': return -ev(n[1]);
      case 'bin': {
        const a = ev(n[2]), b = ev(n[3]);
        return n[1] === '+' ? a + b : n[1] === '-' ? a - b : n[1] === '*' ? a * b : (b ? a / b : 0);
      }
      default: {
        const a = n[2].map(ev);
        switch (n[1]) {
          case 'min': return Math.min(...a);
          case 'max': return Math.max(...a);
          case 'abs': return Math.abs(a[0]);
          case 'clamp': return Math.min(Math.max(a[0], a[1]), a[2]);
          case 'step': return a[1] >= a[0] ? 1 : 0;
          default: {
            const [e0, e1, x] = a;
            const t = e1 === e0 ? 0 : Math.min(Math.max((x - e0) / (e1 - e0), 0), 1);
            return t * t * (3 - 2 * t);
          }
        }
      }
    }
  };
  return Math.min(Math.max(ev(parse(s)), 0), 1);
}

// sorted channel names an expression reads (empty if it does not parse)
export function channels(s) {
  let ast;
  try { ast = parse(s); } catch { return []; }
  const out = new Set();
  const walk = (n) => {
    if (n[0] === 'ch') out.add(n[1]);
    else if (n[0] === 'neg') walk(n[1]);
    else if (n[0] === 'bin') { walk(n[2]); walk(n[3]); }
    else if (n[0] === 'fn') n[2].forEach(walk);
  };
  walk(ast);
  return [...out].sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
}
