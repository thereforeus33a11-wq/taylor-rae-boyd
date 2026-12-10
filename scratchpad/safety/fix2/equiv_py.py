import importlib.util, json, sys
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
sys.argv = ['x']
old = load(sys.argv_[1] if False else __import__('os').environ['OLD'], 'serve_old')
new = load(__import__('os').environ['NEW'], 'serve_new')
xs = json.load(open(__import__('os').environ['XS'], encoding='utf-8'))
js = json.load(open(__import__('os').environ['JSRES'], encoding='utf-8'))
d = dj = 0
for x, j in zip(xs, js):
    p, q = old.kid_check(x), new.kid_check(x)
    if p != q: d += 1
    if (q['kind'] if q['hit'] else '-') != j: dj += 1
print('py samples', len(xs), 'old/new disagreements', d, 'python vs page disagreements', dj)
