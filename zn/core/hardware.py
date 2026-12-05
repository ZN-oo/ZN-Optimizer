import platform, subprocess, json, time, psutil
from .common import load, save

def _ps(cmd):
    try:
        r = subprocess.run(['powershell', '-NoProfile', '-Command', cmd + ' | ConvertTo-Json'],
                           capture_output=True, text=True, timeout=25, creationflags=0x08000000)
        d = json.loads(r.stdout) if r.stdout.strip() else []
        return d if isinstance(d, list) else [d]
    except Exception:
        return []

def tier(p):
    n = p['cores'] or 0
    s = 2 if n >= 8 else 1 if n >= 4 else 0
    s += 2 if p['ram_gb'] >= 24 else 1 if p['ram_gb'] >= 12 else 0
    g = ' '.join(p['gpus']).lower()
    s += 2 if 'rtx' in g else 1 if any(k in g for k in ('gtx', 'radeon rx', 'arc ')) else 0
    s += 1 if any(d['type'] == 'SSD' for d in p['disks']) else 0
    return 'high' if s >= 6 else 'mid' if s >= 3 else 'low'

def detect():
    cpu = _ps('Get-CimInstance Win32_Processor | Select Name')
    gpu = _ps('Get-CimInstance Win32_VideoController | Select Name,AdapterRAM')
    dk = _ps('Get-PhysicalDisk | Select FriendlyName,MediaType')
    mt = {3: 'HDD', 4: 'SSD', 5: 'SCM'}
    p = {
        'cpu': cpu[0]['Name'].strip() if cpu else platform.processor(),
        'cores': psutil.cpu_count(logical=False) or psutil.cpu_count() or 0,
        'threads': psutil.cpu_count() or 0,
        'ram_gb': round(psutil.virtual_memory().total / 2**30, 1),
        'gpus': [g['Name'] for g in gpu],
        'vram_gb': round(max([g.get('AdapterRAM') or 0 for g in gpu] or [0]) / 2**30, 1),
        'disks': [{'name': d['FriendlyName'], 'type': mt.get(d['MediaType'], str(d['MediaType']))} for d in dk],
        'os': platform.platform(), 'ts': time.time()}
    p['tier'] = tier(p)
    save('hardware.json', p)
    return p

def saved():
    h = load('hardware.json', None)
    need = ('cpu', 'cores', 'threads', 'ram_gb', 'gpus', 'vram_gb', 'disks', 'tier')
    return h if isinstance(h, dict) and all(k in h for k in need) else None

def gpu_stats():
    # só funciona com placas NVIDIA (usa o nvidia-smi que vem com o driver); campos "N/A" viram None
    def num(x):
        try: return float(x)
        except ValueError: return None
    try:
        r = subprocess.run(['nvidia-smi', '--query-gpu=utilization.gpu,temperature.gpu,memory.used,memory.total', '--format=csv,noheader,nounits'],
                           capture_output=True, text=True, timeout=4, creationflags=0x08000000)
        u, t, mu, mt = [num(x.strip()) for x in r.stdout.strip().splitlines()[0].split(',')]
        return {'util': u, 'temp': t, 'mem_used': mu, 'mem_total': mt}
    except Exception:
        return None

def latency():
    import socket
    t = time.perf_counter()
    try:
        socket.create_connection(('1.1.1.1', 443), timeout=2).close()
        return (time.perf_counter() - t) * 1000
    except Exception:
        return None
