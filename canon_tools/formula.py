"""formula.py: the drive-expression grammar of SCHEMA.md §7 (parse check and evaluation). formula.mjs is the same."""
import re

FUNCS = {'min': (2, None), 'max': (2, None), 'clamp': (3, 3), 'abs': (1, 1), 'smoothstep': (3, 3), 'step': (2, 2)}
TOK = re.compile(r'\s*(?:(\d+\.\d*|\.\d+|\d+)|([A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*)|(.))')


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
            out.append(('name', name))
        elif op in '+-*/(),':
            out.append(('op', op))
        else:
            raise FormulaError('unexpected %r' % op)
        pos = m.end()
    return out


def parse(s):
    """Return an AST: ('num', x) | ('ch', name) | ('neg', a) | ('bin', op, a, b) | ('fn', name, [args])."""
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

    def expr():
        a = term()
        while peek() in (('op', '+'), ('op', '-')):
            op = take('op')[1]
            a = ('bin', op, a, term())
        return a

    def term():
        a = factor()
        while peek() in (('op', '*'), ('op', '/')):
            op = take('op')[1]
            a = ('bin', op, a, factor())
        return a

    def factor():
        k = peek()
        if k == ('op', '-'):
            take('op')
            return ('neg', factor())
        if k == ('op', '('):
            take('op')
            a = expr()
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
                args = [expr()]
                while peek() == ('op', ','):
                    take('op')
                    args.append(expr())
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
    a = expr()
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


def evaluate(s, channels):
    def ev(n):
        k = n[0]
        if k == 'num':
            return n[1]
        if k == 'ch':
            return float(channels.get(n[1], 0.0))
        if k == 'neg':
            return -ev(n[1])
        if k == 'bin':
            a, b = ev(n[2]), ev(n[3])
            return a + b if n[1] == '+' else a - b if n[1] == '-' else a * b if n[1] == '*' else (a / b if b else 0.0)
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
    return min(max(ev(parse(s)), 0.0), 1.0)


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
        elif n[0] == 'neg':
            walk(n[1])
        elif n[0] == 'bin':
            walk(n[2])
            walk(n[3])
        elif n[0] == 'fn':
            for a in n[2]:
                walk(a)
    walk(ast)
    return sorted(out)
