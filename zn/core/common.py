import os, json, time
_B = os.environ.get('APPDATA', os.path.expanduser('~'))
APP = os.path.join(_B, 'ZN')
if os.path.isdir(os.path.join(_B, 'RedVoid')) and not os.path.exists(APP):
    try: os.rename(os.path.join(_B, 'RedVoid'), APP)  # aproveita os dados da versão anterior
    except OSError: pass
for _d in ('backups', 'games'):
    os.makedirs(os.path.join(APP, _d), exist_ok=True)

def load(name, default):
    try:
        with open(os.path.join(APP, name), encoding='utf-8') as f: d = json.load(f)
        return d if (default is None or isinstance(d, type(default))) else default  # ignora arquivo com formato inesperado
    except Exception:
        return default

def save(name, data):
    with open(os.path.join(APP, name), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

def log(msg):
    with open(os.path.join(APP, 'redvoid.log'), 'a', encoding='utf-8') as f:
        f.write(time.strftime('%Y-%m-%d %H:%M:%S ') + msg + '\n')

def fmt(n):
    for u in ('B', 'KB', 'MB', 'GB'):
        if n < 1024 or u == 'GB':
            return f'{n:.1f} {u}'
        n /= 1024
