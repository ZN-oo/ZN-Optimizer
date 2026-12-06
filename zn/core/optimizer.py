import os, sys, re, json, glob, time, shutil, subprocess, psutil
from .common import APP, load, save, log

BASE = getattr(sys, '_MEIPASS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
HIGH = '8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c'
LV = ['low', 'mid', 'high']
NOWIN = 0x08000000
GENERIC = {
    'low': {'Resolução': '720p–900p', 'Qualidade geral': 'Baixa', 'Sombras/efeitos': 'Mínimo ou desligado', 'Anti-aliasing': 'Desligado', 'Limite de FPS': '60'},
    'mid': {'Resolução': '1080p', 'Qualidade geral': 'Média', 'Sombras/efeitos': 'Médio', 'Anti-aliasing': 'FXAA/TAA', 'Limite de FPS': '60 ou taxa do monitor'},
    'high': {'Resolução': '1080p–1440p', 'Qualidade geral': 'Alta', 'Sombras/efeitos': 'Alto', 'Anti-aliasing': 'TAA/MSAA 2x', 'Limite de FPS': 'taxa do monitor'}}
ACTIONS = {
    'power': {'title': 'Plano de energia: Alto desempenho', 'why': 'pode reduzir comportamentos de economia de energia; ganho depende do hardware.', 'risk': 'mais consumo e temperatura; em notebooks pode reduzir a autonomia. Restaurado ao desfazer.'},
    'priority': {'title': 'Prioridade acima do normal para o processo do jogo', 'why': 'dá uma preferência moderada ao jogo sem usar prioridade alta.', 'risk': 'não garante aumento de FPS e pode afetar outras tarefas. Volta ao normal ao desfazer.'},
    'cache': {'title': 'Limpar cache do jogo', 'why': 'cache corrompido causa travadas; é recriado sozinho.', 'risk': 'primeiro carregamento mais lento. Mods e configs não são tocados.'}}

def library():
    games = []
    for d in (os.path.join(BASE, 'data', 'games'), os.path.join(APP, 'games')):
        for f in glob.glob(os.path.join(d, '*.json')):
            try:
                with open(f, encoding='utf-8') as fh: data = json.load(fh)
                games += [x for x in data if isinstance(x, dict) and isinstance(x.get('name'), str)] if isinstance(data, list) else []
            except Exception as e:
                log(f'Perfil inválido {f}: {e}')
    return games

def running(g):
    exes = {e.lower() for e in g.get('exe', [])}
    return [p for p in psutil.process_iter(['name']) if (p.info['name'] or '').lower() in exes]

def running_names():
    return {(p.info['name'] or '').lower() for p in psutil.process_iter(['name'])}

def is_running(g, names):
    return any(e.lower() in names for e in g.get('exe', []))

def analyze(hw, g):
    r = []; m = psutil.virtual_memory()
    if hw['ram_gb'] < g.get('ram_gb', 8): r.append(f"RAM total ({hw['ram_gb']} GB) abaixo do recomendado ({g.get('ram_gb', 8)} GB).")
    if hw['vram_gb'] and hw['vram_gb'] < g.get('vram_gb', 2): r.append(f"VRAM detectada (~{hw['vram_gb']} GB) abaixo do recomendado ({g.get('vram_gb', 2)} GB). O Windows pode reportar no máximo 4 GB por esse método.")
    if hw['cores'] and hw['cores'] < g.get('cores', 4): r.append(f"Poucos núcleos físicos ({hw['cores']}) para este jogo.")
    if not any(d['type'] == 'SSD' for d in hw['disks']): r.append('Nenhum SSD detectado: carregamentos e travadas tendem a piorar.')
    if m.available < 2 * 2**30:
        top = sorted(psutil.process_iter(['name', 'memory_info']), key=lambda p: p.info['memory_info'].rss if p.info['memory_info'] else 0, reverse=True)[:3]
        r.append('Pouca RAM livre agora. Maiores consumidores: ' + ', '.join(p.info['name'] or '?' for p in top))
    return r or ['Nenhum gargalo evidente nos dados coletados.']

def emulator_cfg(hw, mode):
    cores = max(2, min(4, (hw['threads'] or 4) // 2))
    ram = int(max(1536, min(4096, hw['ram_gb'] * 1024 * 0.35)) // 512 * 512)
    if mode == 'seguro': cores, ram = max(2, cores - 1), max(1536, ram - 512)
    return {'Núcleos para o emulador': cores, 'RAM para o emulador': f'{ram} MB'}

def plan(hw, g, mode):
    i = LV.index(hw['tier'])
    if mode == 'desempenho': i = max(0, i - 1)  # menos qualidade visual = mais FPS
    lv = LV[i]
    s = dict((g.get('settings') or {}).get(lv) or GENERIC[lv])
    if g.get('emulator'): s.update(emulator_cfg(hw, mode))
    acts = [] if mode == 'seguro' else ['power', 'priority']

    return {'level': lv, 'bottlenecks': analyze(hw, g), 'settings': s, 'actions': acts}

def apply(g, ids):
    st = load('state.json', {}); old = load(st['active'], {}) if st.get('active') else {}
    b = {'game': g['name'], 'ts': time.time(), 'prio': dict(old.get('prio', {}))}; msgs = []  # mantém o ORIGINAL se já havia alteração ativa
    if old.get('power'): b['power'] = old['power']
    if 'power' in ids:
        prev = None
        if 'power' not in b:
            out = subprocess.run(['powercfg', '/getactivescheme'], capture_output=True, text=True, creationflags=NOWIN).stdout
            m = re.search(r'[0-9a-fA-F-]{36}', out); prev = m.group(0) if m else None
        r = subprocess.run(['powercfg', '/setactive', HIGH], capture_output=True, creationflags=NOWIN)
        if r.returncode == 0:
            if prev: b['power'] = prev
            msgs.append('Plano Alto desempenho ativado.')
        else: msgs.append('Plano Alto desempenho indisponível neste PC (nada alterado).')
    if 'priority' in ids:
        n = 0
        for p in running(g):
            if str(p.pid) in b['prio']: continue
            try: b['prio'][str(p.pid)] = p.nice(); p.nice(psutil.ABOVE_NORMAL_PRIORITY_CLASS); n += 1
            except Exception: pass
        msgs.append(f'Prioridade alta em {n} processo(s) do jogo (abra o jogo antes, se 0).')
    if 'cache' in ids:
        n = 0
        for d in g.get('cache_dirs', []):
            d = os.path.expandvars(d)
            if os.path.isdir(d): shutil.rmtree(d, ignore_errors=True); n += 1
        msgs.append(f'{n} pasta(s) de cache limpas (não restaurável; é recriada pelo jogo).')
    f = f"backups/{time.strftime('%Y%m%d_%H%M%S')}_{g['name']}.json"
    save(f, b); st['active'] = f
    st['last'] = time.strftime('%d/%m/%Y %H:%M') + f" — perfil aplicado: {g['name']}"
    save('state.json', st); log('Aplicado: ' + ', '.join(ids) + ' em ' + g['name'])
    return msgs

def boost_new(g):
    # jogos como o FiveM abrem processos novos depois: coloca prioridade neles também
    st = load('state.json', {}); f = st.get('active')
    if not f: return
    b = load(f, {}); n = 0
    for p in running(g):
        if str(p.pid) in b.setdefault('prio', {}): continue
        try: b['prio'][str(p.pid)] = p.nice(); p.nice(psutil.ABOVE_NORMAL_PRIORITY_CLASS); n += 1
        except Exception: pass
    if n: save(f, b)

def restore():
    st = load('state.json', {}); f = st.get('active')
    if not f: return 'Não há alterações ativas para desfazer.'
    b = load(f, {})
    if b.get('power'): subprocess.run(['powercfg', '/setactive', b['power']], capture_output=True, creationflags=NOWIN)
    for pid, n in b.get('prio', {}).items():
        try: psutil.Process(int(pid)).nice(n)
        except Exception: pass
    st['active'] = None; save('state.json', st); log('Restaurado: ' + f)
    return 'Plano de energia e prioridades restaurados.'
