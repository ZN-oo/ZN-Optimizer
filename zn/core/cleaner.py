import os, shutil
from .common import load, log

def targets():
    e = os.environ; L = e.get('LOCALAPPDATA', ''); W = e.get('WINDIR', r'C:\Windows')
    c = r'\User Data\Default\Cache\Cache_Data'
    return [('Temp do usuário', e.get('TEMP', ''), ''), ('Temp do Windows', W + r'\Temp', ''),
            ('Miniaturas', L + r'\Microsoft\Windows\Explorer', 'thumbcache'),
            ('Cache Chrome', L + r'\Google\Chrome' + c, ''), ('Cache Edge', L + r'\Microsoft\Edge' + c, ''),
            ('Cache Brave', L + r'\BraveSoftware\Brave-Browser' + c, '')]

def size(p):
    if os.path.isfile(p):
        try: return os.path.getsize(p)
        except OSError: return 0
    t = 0
    for r, _, fs in os.walk(p):
        for f in fs:
            try: t += os.path.getsize(os.path.join(r, f))
            except OSError: pass
    return t

def scan():
    ex = [x.lower() for x in load('state.json', {}).get('exclusions', [])]
    out = []
    for cat, d, pre in targets():
        if not d or not os.path.isdir(d): continue
        try: names = os.listdir(d)
        except OSError: continue
        for n in names:
            p = os.path.join(d, n)
            if pre and not n.lower().startswith(pre): continue
            if any(p.lower().startswith(x) for x in ex): continue
            out.append((cat, p, size(p)))
    return out

def _inside(p, d):
    p, d = os.path.normcase(os.path.abspath(p)), os.path.normcase(os.path.abspath(d))
    return p.startswith(d.rstrip(os.sep) + os.sep)

def delete(paths):
    ok = [d for _, d, _ in targets() if d]
    freed = fail = 0
    for p in paths:
        if os.path.islink(p) or not any(_inside(p, d) for d in ok): continue  # nunca a pasta alvo em si, nem vizinhas
        s = size(p)
        try:
            shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else os.remove(p)
        except OSError:
            pass
        left = size(p) if os.path.exists(p) else 0
        freed += s - left
        fail += 1 if left else 0
    log(f'Limpeza: {freed} bytes liberados, {fail} itens em uso/ignorados')
    return freed, fail
