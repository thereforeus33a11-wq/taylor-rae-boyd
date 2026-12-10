"""formula.py: the expression grammar of SCHEMA.md §7 (map drives, deformer drives, z-switch and view conditions).
formula.mjs is the same: same tokens, same limits, same results.

    expr  := or
    or    := and ('or' and)*
    and   := not ('and' not)*
    not   := 'not' not | cmp
    cmp   := sum (('<' | '<=' | '>' | '>=' | '==' | '!=') sum)?
    sum   := term (('+' | '-') term)*
    term  := unary (('*' | '/') unary)*
    unary := '-' unary | atom
    atom  := number | channel | func '(' expr (',' expr)* ')' | '(' expr ')'

`true` and `false` are the constants 1 and 0 (reserved, like and / or / not: never channel names).
Comparisons and logic give 0 or 1; x / 0 gives 0. At most MAX_LEN characters and MAX_DEPTH levels of nesting
(parentheses, function calls, unary minus and not), so no input can exhaust the stack in either language."""
import re

FUNCS = {'min': (2, None), 'max': (2, None), 'clamp': (3, 3), 'abs': (1, 1), 'smoothstep': (3, 3), 'step': (2, 2)}
KEYWORDS = {'and', 'or', 'not'}
CONSTANTS = {'true': 1.0, 'false': 0.0}
RESERVED = KEYWORDS | set(CONSTANTS)          # never channel names
CMP = ('<=', '>=', '==', '!=', '<', '>')
MAX_LEN = 512
MAX_DEPTH = 32
TOK = re.compile(r'\s*(?:(\d+\.\d*|\.\d+|\d+)|([A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*)|(<=|>=|==|!=|.))')


class FormulaError(Exception):
    pass


def tokens(s):
    out = []
    pos = 0
    s = s.rstrip()
    while pos < len(s):
        m = TOK.match(s, pos)
        if not m or m.end() == pos:
            break
        num, name, op = m.groups()
        if num is not None:
            out.append(('num', float(num)))
        elif name is not None:
            if name in KEYWORDS:
                out.append(('kw', name))
            elif name in CONSTANTS:
                out.append(('num', CONSTANTS[name]))
            else:
                out.append(('name', name))
        elif op in CMP or op in '+-*/(),':
            out.append(('op', op))
        else:
            raise FormulaError('unexpected %r' % op)
        pos = m.end()
    return out


def parse(s):
    """AST: ('num', x) | ('ch', name) | ('neg', a) | ('not', a) | ('bin', op, a, b) | ('fn', name, [args])."""
    if len(s) > MAX_LEN:
        raise FormulaError('longer than %d characters' % MAX_LEN)
    t = tokens(s)
    i = [0]

    def peek():
        return t[i[0]] if i[0] < len(t) else ('end', None)

    def take(kind, val=None):
        k = peek()
        if k[0] != kind or (val is not None and k[1] != val):
            raise FormulaError('expected %s at token %d' % (val or kind, i[0]))
        i[0] += 1
        return k

    def deeper(depth):
        if depth + 1 > MAX_DEPTH:
            raise FormulaError('nested deeper than %d' % MAX_DEPTH)
        return depth + 1

    def p_or(dp):
        a = p_and(dp)
        while peek() == ('kw', 'or'):
            take('kw')
            a = ('bin', 'or', a, p_and(dp))
        return a

    def p_and(dp):
        a = p_not(dp)
        while peek() == ('kw', 'and'):
            take('kw')
            a = ('bin', 'and', a, p_not(dp))
        return a

    def p_not(dp):
        if peek() == ('kw', 'not'):
            take('kw')
            return ('not', p_not(deeper(dp)))
        return p_cmp(dp)

    def p_cmp(dp):
        a = p_sum(dp)
        k = peek()
        if k[0] == 'op' and k[1] in CMP:
            take('op')
            a = ('bin', k[1], a, p_sum(dp))
        return a

    def p_sum(dp):
        a = p_term(dp)
        while peek() in (('op', '+'), ('op', '-')):
            op = take('op')[1]
            a = ('bin', op, a, p_term(dp))
        return a

    def p_term(dp):
        a = p_unary(dp)
        while peek() in (('op', '*'), ('op', '/')):
            op = take('op')[1]
            a = ('bin', op, a, p_unary(dp))
        return a

    def p_unary(dp):
        if peek() == ('op', '-'):
            take('op')
            return ('neg', p_unary(deeper(dp)))
        return atom(dp)

    def atom(dp):
        k = peek()
        if k == ('op', '('):
            take('op')
            a = p_or(deeper(dp))
            take('op', ')')
            return a
        if k[0] == 'num':
            take('num')
            return ('num', k[1])
        if k[0] == 'name':
            take('name')
            if peek() == ('op', '('):
                if k[1] not in FUNCS:
                    raise FormulaError('unknown function %s' % k[1])
                take('op')
                d2 = deeper(dp)
                args = [p_or(d2)]
                while peek() == ('op', ','):
                    take('op')
                    args.append(p_or(d2))
                take('op', ')')
                lo, hi = FUNCS[k[1]]
                if len(args) < lo or (hi is not None and len(args) > hi):
                    raise FormulaError('%s takes %s arguments' % (k[1], lo if hi == lo else '%d+' % lo))
                return ('fn', k[1], args)
            if k[1] in FUNCS:
                raise FormulaError('%s is a function' % k[1])
            return ('ch', k[1])
        raise FormulaError('unexpected token %d' % i[0])

    if not t:
        raise FormulaError('empty')
    a = p_or(0)
    if i[0] != len(t):
        raise FormulaError('trailing tokens')
    return a


def check(s):
    """None if s parses, else the reason."""
    try:
        parse(s)
        return None
    except FormulaError as e:
        return str(e)


def value(s, channels):
    """The raw value of an expression (conditions give 0 or 1)."""
    def ev(n):
        k = n[0]
        if k == 'num':
            return n[1]
        if k == 'ch':
            return float(channels.get(n[1], 0.0))
        if k == 'neg':
            return -ev(n[1])
        if k == 'not':
            return 0.0 if ev(n[1]) else 1.0
        if k == 'bin':
            op = n[1]
            if op == 'and':
                return 1.0 if ev(n[2]) and ev(n[3]) else 0.0
            if op == 'or':
                return 1.0 if ev(n[2]) or ev(n[3]) else 0.0
            a, b = ev(n[2]), ev(n[3])
            if op == '+':
                return a + b
            if op == '-':
                return a - b
            if op == '*':
                return a * b
            if op == '/':
                return a / b if b else 0.0
            return 1.0 if {'<': a < b, '<=': a <= b, '>': a > b, '>=': a >= b, '==': a == b, '!=': a != b}[op] else 0.0
        f, a = n[1], [ev(x) for x in n[2]]
        if f == 'min':
            return min(a)
        if f == 'max':
            return max(a)
        if f == 'abs':
            return abs(a[0])
        if f == 'clamp':
            return min(max(a[0], a[1]), a[2])
        if f == 'step':
            return 1.0 if a[1] >= a[0] else 0.0
        e0, e1, x = a
        t = 0.0 if e1 == e0 else min(max((x - e0) / (e1 - e0), 0.0), 1.0)
        return t * t * (3 - 2 * t)
    return ev(parse(s))


def evaluate(s, channels):
    """A drive's value clamped to 0..1 (a map's opacity)."""
    return min(max(value(s, channels), 0.0), 1.0)


def channels(s):
    """Sorted channel names an expression reads (empty if it does not parse)."""
    try:
        ast = parse(s)
    except FormulaError:
        return []
    out = set()

    def walk(n):
        if n[0] == 'ch':
            out.add(n[1])
        elif n[0] in ('neg', 'not'):
            walk(n[1])
        elif n[0] == 'bin':
            walk(n[2])
            walk(n[3])
        elif n[0] == 'fn':
            for a in n[2]:
                walk(a)
    walk(ast)
    return sorted(out)
