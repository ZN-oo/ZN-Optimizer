"""Curated, evidence-labelled Windows and GPU gaming optimizations.

This module only describes safe, reversible recommendations. It does not alter
Windows settings, the registry, services, firmware, drivers or game files.
"""
from __future__ import annotations

from typing import Any


GENERAL = [
    {
        "id": "game_mode",
        "title": "Modo de Jogo do Windows",
        "category": "Windows",
        "level": "CONDICIONAL",
        "applies": "Windows 10/11",
        "effect": "O Windows prioriza atividades associadas ao jogo. Pode ajudar a reduzir interferência em alguns PCs; não garante aumento de FPS.",
        "tradeoff": "Compare ligado e desligado no mesmo jogo. O resultado depende do sistema e dos programas em segundo plano.",
        "action_label": "Abrir Modo de Jogo",
        "settings_uri": "ms-settings:gaming-gamemode",
        "source_label": "Guia de latência NVIDIA",
        "source_url": "https://www.nvidia.com/en-us/geforce/guides/system-latency-optimization-guide/",
        "validation": "A função é documentada pelo fornecedor; ganho de desempenho é condicional e deve ser medido no PC.",
    },
    {
        "id": "startup_apps",
        "title": "Revisar aplicativos de inicialização",
        "category": "Windows",
        "level": "DOCUMENTADO",
        "applies": "Windows 10/11",
        "effect": "Desativar somente aplicativos que você não precisa abrir junto com o Windows pode reduzir atividade em segundo plano e acelerar a inicialização.",
        "tradeoff": "Não desative antivírus, drivers, áudio, touchpad, componentes do fabricante ou programas de que você depende. O efeito em FPS durante o jogo pode ser pequeno ou nulo.",
        "action_label": "Abrir aplicativos de inicialização",
        "settings_uri": "ms-settings:startupapps",
        "source_label": "Microsoft Support",
        "source_url": "https://support.microsoft.com/en-us/windows/experience/performance-optimization/tips-to-improve-pc-performance-in-windows",
        "validation": "A Microsoft documenta redução de atividade de fundo e melhoria de inicialização; não afirma um ganho fixo de FPS.",
    },
    {
        "id": "gpu_per_app",
        "title": "Escolher GPU de alto desempenho por jogo",
        "category": "Gráficos do Windows",
        "level": "CONDICIONAL",
        "applies": "Notebooks/PCs com duas ou mais GPUs (integrada + dedicada)",
        "effect": "Permite indicar ao Windows qual GPU deve executar um jogo específico; pode evitar que um jogo use por engano a GPU de economia de energia.",
        "tradeoff": "Não aumenta o desempenho de um PC que tem apenas uma GPU. Em notebooks, pode aumentar consumo e temperatura.",
        "action_label": "Abrir gráficos por aplicativo",
        "settings_uri": "ms-settings:display-graphics",
        "source_label": "ASUS Support — GPU Mode / Windows Graphics",
        "source_url": "https://www.asus.com/us/support/faq/1046445/",
        "validation": "A ASUS documenta seleção de GPU dedicada e preferência gráfica por aplicativo em sistemas híbridos. A disponibilidade dos menus varia conforme modelo, GPU e versão do Windows.",
        "hybrid_only": True,
    },
    {
        "id": "power_mode",
        "title": "Modo de energia: Melhor desempenho",
        "category": "Energia",
        "level": "CONDICIONAL",
        "applies": "Windows 11: Melhor desempenho; Windows 10: plano Alto desempenho, quando disponível. Em notebooks, prefira testar ligado à tomada.",
        "effect": "Pode permitir que o processador alcance desempenho mais alto quando necessário.",
        "tradeoff": "Aumenta consumo e pode elevar temperatura e ruído. Em notebooks, reduz a autonomia. Não force o processador em 100% nem duplique planos ocultos.",
        "action_label": "Abrir energia do Windows",
        "settings_uri": "ms-settings:powersleep",
        "source_label": "Microsoft Support",
        "source_url": "https://support.microsoft.com/en-us/windows/experience/performance-optimization/tips-to-improve-pc-performance-in-windows",
        "validation": "No Windows 11, a Microsoft descreve o modo Melhor desempenho e seu custo de energia; no Windows 10, a disponibilidade do plano Alto desempenho depende da edição e configuração. O ganho depende dos limites térmicos/energéticos do PC.",
    },
    {
        "id": "storage_sense",
        "title": "Liberar espaço com Storage Sense",
        "category": "Armazenamento",
        "level": "CONDICIONAL",
        "applies": "Windows 10/11, principalmente quando o disco está quase cheio",
        "effect": "Remove arquivos temporários e itens escolhidos para recuperar espaço. Pode ajudar quando há pouco espaço disponível.",
        "tradeoff": "Revise Downloads, Lixeira e conteúdo em nuvem antes de limpar. Liberar espaço não aumenta automaticamente o FPS se o disco já tem espaço suficiente.",
        "action_label": "Abrir Armazenamento",
        "settings_uri": "ms-settings:storage",
        "source_label": "Microsoft Support — Storage Sense",
        "source_url": "https://support.microsoft.com/en-us/windows/experience/storage-filemanagement/manage-drive-space-with-storage-sense",
        "validation": "Função oficial documentada; benefício é principalmente espaço e manutenção, não um aumento garantido de FPS.",
    },
    {
        "id": "refresh_rate",
        "title": "Conferir a taxa de atualização do monitor",
        "category": "Tela",
        "level": "DOCUMENTADO",
        "applies": "Monitores que suportam mais de 60 Hz",
        "effect": "Selecionar uma taxa suportada maior permite que a tela atualize mais vezes por segundo e pode deixar o movimento mais fluido.",
        "tradeoff": "Não cria FPS que a GPU não produz. A lista depende do monitor, conexão e resolução; VRR pode mudar o que é recomendado.",
        "action_label": "Abrir tela avançada",
        "settings_uri": "ms-settings:display-advanced",
        "source_label": "Microsoft Support",
        "source_url": "https://support.microsoft.com/pt-br/windows/hardware/display-graphics/change-the-refresh-rate-on-your-monitor-in-windows",
        "validation": "A Microsoft documenta onde verificar e quais taxas são compatíveis com o monitor.",
    },
    {
        "id": "upscalers",
        "title": "Ativar DLSS, FSR ou XeSS quando disponíveis",
        "category": "Gráficos",
        "level": "CONDICIONAL",
        "applies": "Jogos compatíveis; depende da GPU, do modo e do jogo",
        "effect": "Renderiza internamente em resolução menor e reconstrói a imagem. Em cenário limitado pela GPU, o modo Performance pode elevar FPS.",
        "tradeoff": "Modos mais agressivos podem reduzir nitidez ou criar artefatos. Comece por Qualidade e compare na mesma cena.",
        "action_label": "Abrir guia Intel XeSS",
        "source_label": "NVIDIA, AMD e Intel",
        "source_url": "https://www.intel.com/content/www/us/en/support/articles/000095999/graphics.html",
        "source_links": [
            {"label": "NVIDIA DLSS", "url": "https://www.nvidia.com/en-us/geforce/technologies/dlss/"},
            {"label": "AMD FSR", "url": "https://www.amd.com/pt/products/graphics/technologies/fidelityfx/super-resolution.html"},
            {"label": "Intel XeSS", "url": "https://www.intel.com/content/www/us/en/support/articles/000095999/graphics.html"},
        ],
        "validation": "Tecnologias documentadas pelos fabricantes; só funcionam se o jogo oferecer a opção e a GPU/versão forem compatíveis.",
    },
    {
        "id": "fps_cap",
        "title": "Testar limite de FPS estável",
        "category": "Desempenho",
        "level": "CONDICIONAL",
        "applies": "Jogos em que a GPU fica no limite, ou quando você quer reduzir consumo e calor",
        "effect": "Um limite de FPS estável pode reduzir oscilações de carga, consumo e temperatura. Teste primeiro o limitador do próprio jogo.",
        "tradeoff": "Um limite baixo demais reduz a taxa de quadros. Não aumenta o FPS máximo; escolha um valor que seu PC sustente e compare a fluidez.",
        "action_label": "Abrir guia de limite NVIDIA",
        "source_label": "NVIDIA Control Panel Help",
        "source_url": "https://www.nvidia.com/content/Control-Panel-Help/vLatest/en-us/mergedProjects/nv3d/Manage_3D_Settings_%28reference%29.htm",
        "validation": "A NVIDIA documenta o limitador de FPS e os cenários em que ele pode ajudar com energia e latência; o valor ideal depende do jogo/monitor.",
    },
    {
        "id": "windowed_optimizations",
        "title": "Otimizações para jogos em janela",
        "category": "Windows 11",
        "level": "CONDICIONAL",
        "applies": "Windows 11 · DirectX 10/11 · janela ou sem bordas",
        "effect": "Usa o modelo flip compatível para reduzir latência de quadros e habilitar recursos modernos em jogos suportados.",
        "tradeoff": "Não se aplica a todos os jogos ou APIs. Reinicie o jogo e compare; o Windows pode ativar automaticamente com Auto HDR.",
        "action_label": "Abrir configurações gráficas",
        "settings_uri": "ms-settings:display-graphics",
        "source_label": "Microsoft Support",
        "source_url": "https://support.microsoft.com/en-us/windows/hardware/display-graphics/optimizations-for-windowed-games-in-windows-11",
        "validation": "A Microsoft especifica as APIs, modos de janela e limitações suportadas.",
        "windows11_only": True,
    },
    {
        "id": "visual_effects",
        "title": "Reduzir efeitos visuais do Windows",
        "category": "Windows",
        "level": "CONDICIONAL",
        "applies": "PCs de entrada ou com recursos limitados",
        "effect": "Pode melhorar a responsividade da interface e reduzir alguns efeitos visuais do sistema.",
        "tradeoff": "Não é uma otimização comprovada de FPS dentro dos jogos e deixa o Windows visualmente mais simples. Não é necessário em todos os PCs.",
        "action_label": "Abrir guia da Microsoft",
        "source_label": "Microsoft Support",
        "source_url": "https://support.microsoft.com/en-us/windows/experience/performance-optimization/tips-to-improve-pc-performance-in-windows",
        "validation": "A Microsoft diz que efeitos visuais consomem recursos e podem afetar a responsividade; não quantifica FPS.",
    },
    {
        "id": "background_capture",
        "title": "Revisar gravação e captura em segundo plano",
        "category": "Windows",
        "level": "CONDICIONAL",
        "applies": "Somente se você não usa gravação, clipes automáticos ou captura de fundo",
        "effect": "Desativar gravações que você não usa pode reduzir atividade em segundo plano.",
        "tradeoff": "Você pode perder clipes automáticos e gravação em segundo plano. Mantenha o recurso se ele for importante para você.",
        "action_label": "Abrir configurações de captura",
        "settings_uri": "ms-settings:gaming-captures",
        "source_label": "Windows Settings",
        "source_url": "https://support.microsoft.com/en-us/windows/experience/performance-optimization/tips-to-improve-pc-performance-in-windows",
        "validation": "Recomendação condicional: teste somente se a captura estiver ativa e consumir recursos.",
    },
]

NVIDIA = [
    {
        "id": "nvidia_reflex",
        "title": "NVIDIA Reflex dentro do jogo",
        "category": "NVIDIA",
        "level": "CONDICIONAL",
        "applies": "GPU NVIDIA e jogo com suporte a Reflex",
        "effect": "Sincroniza o trabalho de CPU e GPU para reduzir a latência do PC. Procure a opção NVIDIA Reflex no menu do jogo.",
        "tradeoff": "É redução de latência, não necessariamente mais FPS. Se Reflex estiver disponível, não combine com Ultra Low Latency do driver esperando um efeito extra: Reflex sobrepõe esse recurso.",
        "action_label": "Abrir guia NVIDIA Reflex",
        "source_label": "NVIDIA GeForce",
        "source_url": "https://www.nvidia.com/en-us/geforce/guides/system-latency-optimization-guide/",
        "validation": "A NVIDIA documenta a função e a relação com Ultra Low Latency; só vale em jogos compatíveis.",
    },
    {
        "id": "nvidia_driver_low_latency",
        "title": "NVIDIA Low Latency Mode (somente sem Reflex)",
        "category": "NVIDIA",
        "level": "CONDICIONAL",
        "applies": "GPU NVIDIA em jogos sem opção NVIDIA Reflex",
        "effect": "Reduz a quantidade de quadros que a CPU prepara na fila, priorizando latência.",
        "tradeoff": "Se o jogo oferece NVIDIA Reflex, prefira testar Reflex no jogo; ativar também Low Latency Mode não soma os efeitos, pois Reflex sobrepõe essa função. Compare a fluidez.",
        "action_label": "Abrir guia de latência NVIDIA",
        "source_label": "NVIDIA GeForce",
        "source_url": "https://www.nvidia.com/en-us/geforce/guides/system-latency-optimization-guide/",
        "validation": "A NVIDIA explica On/Ultra e documenta que Reflex se sobrepõe ao Low Latency Mode.",
    },
    {
        "id": "nvidia_shader_cache",
        "title": "Manter o cache de shaders do driver",
        "category": "NVIDIA",
        "level": "DOCUMENTADO",
        "applies": "GPU NVIDIA",
        "effect": "O cache guarda shaders compilados para que execuções posteriores não precisem compilá-los de novo, ajudando a reduzir travadas de compilação.",
        "tradeoff": "Não limpe o cache rotineiramente como “tweak”. Depois de atualização de driver, a reconstrução pode causar travadas temporárias na primeira execução.",
        "action_label": "Abrir documentação do cache",
        "source_label": "NVIDIA Control Panel Help",
        "source_url": "https://www.nvidia.com/content/Control-Panel-Help/vLatest/en-us/mergedProjects/nv3d/Manage_3D_Settings_%28reference%29.htm",
        "validation": "Documentação oficial explica a função e alerta que a instalação de driver apaga o cache.",
    },
]

AMD = [
    {
        "id": "amd_anti_lag",
        "title": "AMD Radeon Anti-Lag",
        "category": "AMD Radeon",
        "level": "CONDICIONAL",
        "applies": "GPU AMD Radeon e jogo/API compatível",
        "effect": "Pode reduzir a latência entre entrada e resposta visual, especialmente em cenários limitados pela GPU.",
        "tradeoff": "Não é um aumento geral de FPS. Teste por jogo e compare a sensação de fluidez; não habilite junto com Radeon Chill, que desativa Anti-Lag.",
        "action_label": "Abrir guia AMD Anti-Lag",
        "source_label": "AMD Support",
        "source_url": "https://www.amd.com/en/resources/support-articles/faqs/DH3-033.html",
        "validation": "A AMD documenta os cenários de uso e a incompatibilidade com Radeon Chill.",
    },
    {
        "id": "amd_boost",
        "title": "AMD Radeon Boost",
        "category": "AMD Radeon",
        "level": "CONDICIONAL",
        "applies": "GPU AMD Radeon e jogos compatíveis; útil quando a GPU é o limite",
        "effect": "Ajusta dinamicamente a resolução durante movimento para tentar aumentar desempenho.",
        "tradeoff": "Pode reduzir qualidade/nitidez da imagem. Ative por jogo e compare antes/depois.",
        "action_label": "Abrir guia AMD Boost",
        "source_label": "AMD Support",
        "source_url": "https://www.amd.com/en/resources/support-articles/faqs/DH3-033.html",
        "validation": "A AMD explica que o ganho depende de limitação pela GPU e da redução dinâmica de resolução.",
    },
    {
        "id": "amd_chill",
        "title": "AMD Radeon Chill (economia e limite de FPS)",
        "category": "AMD Radeon",
        "level": "CONDICIONAL",
        "applies": "GPU AMD Radeon e jogos compatíveis",
        "effect": "Regula dinamicamente o FPS para economizar energia e reduzir temperatura quando pouca ação ocorre.",
        "tradeoff": "Não é um FPS booster; não funciona em conjunto com Radeon Anti-Lag/Boost. Use para limitar consumo/temperatura, não para buscar FPS máximo.",
        "action_label": "Abrir guia AMD Chill",
        "source_label": "AMD Support",
        "source_url": "https://www.amd.com/en/resources/support-articles/faqs/DH3-033.html",
        "validation": "A AMD documenta a finalidade de economia e a incompatibilidade entre esses recursos.",
    },
]

COMMUNITY_SOURCES = [
    {
        "platform": "YouTube",
        "title": "Windows 11 gaming: ajustes e debloat (leStripeZ, 21/05/2026)",
        "url": "https://www.youtube.com/watch?v=c-EiQOplgUE",
        "note": "A descrição lista Game Mode, inicialização, energia, HAGS, VRR e debloat. É uma fonte de ideias; não comprova que cada ajuste funcione em todo PC.",
    },
    {
        "platform": "YouTube",
        "title": "Every PC Tweak To Boost FPS (Benchmarked 2026)",
        "url": "https://www.youtube.com/watch?v=eVkAjpRa18Y",
        "note": "O criador afirma testar tweaks em benchmark e também promove seu próprio pacote. Sem metodologia independente e resultados por hardware, não tratamos as afirmações como prova universal.",
    },
    {
        "platform": "YouTube",
        "title": "Is Windows Game Mode Killing Your FPS? ON vs OFF",
        "url": "https://www.youtube.com/watch?v=iIAz1b6Pjp4",
        "note": "Vídeo compara Modo de Jogo ligado/desligado em dois jogos; reforça que a opção deve ser medida no próprio PC, mas o teste não representa todos os hardwares.",
    },
    {
        "platform": "Reddit",
        "title": "Windows 10/11 Optimization Guide (atualizado em 12/04/2025)",
        "url": "https://www.reddit.com/r/OptimizedGaming/comments/su6cq7/windows_1011_optimization_guide/",
        "note": "Guia da comunidade recomenda ponto de restauração e cuidado ao desativar recursos de que você depende. Não é documentação oficial.",
    },
    {
        "platform": "Reddit",
        "title": "Aviso da comunidade sobre ferramentas de tweak fechadas",
        "url": "https://www.reddit.com/r/OptimizedGaming/comments/1kye9u0/warning_avoid_any_tweak_or_optimization_tools/",
        "note": "Moderadores alertam para ferramentas fechadas que prometem ganhos mágicos e podem ser inúteis ou maliciosas. Preferimos ajustes transparentes e reversíveis.",
    },
]

EXCLUDED_TWEAKS = [
    {
        "title": "Forçar HAGS (agendamento de GPU por hardware) ligado/desligado em todos os PCs",
        "reason": "O benefício não é universal e depende de GPU, driver e jogo; o ZN não escolhe um estado global sem teste comparativo no próprio PC.",
    },
    {
        "title": "Pacotes de debloat e scripts de registry baixados de redes sociais",
        "reason": "Não entram como ações automáticas: podem remover recursos importantes, alterar serviços sem diagnóstico e dificultar a reversão.",
    },
    {
        "title": "Desativar Defender, firewall, Windows Update ou serviços essenciais",
        "reason": "Risco de segurança, estabilidade e compatibilidade supera qualquer ganho universal não demonstrado.",
    },
    {
        "title": "HPET, BCDedit, timer resolution e comandos de boot como receita universal",
        "reason": "Resultados dependem da plataforma e do aplicativo; não há um ajuste universal seguro que o ZN deva aplicar automaticamente.",
    },
    {
        "title": "Forçar 100% de CPU, plano Ultimate Performance ou ajustes globais de prioridade",
        "reason": "Podem aumentar energia, temperatura e ruído sem benefício garantido no jogo. O ZN não força esses valores.",
    },
    {
        "title": "Limpar cache de shaders/jogos para ganhar FPS",
        "reason": "Cache existe para evitar recompilações e carregamentos repetidos; apagar pode causar travadas temporárias. O ZN não faz isso automaticamente.",
    },
    {
        "title": "Mudar DNS para baixar o ping de uma partida já conectada",
        "reason": "DNS ajuda a resolver nomes; não muda diretamente a rota/latência da sessão de jogo já estabelecida.",
    },
]


def _gpu_vendors(hw: dict[str, Any] | None) -> set[str]:
    names = (hw.get("gpus") or []) if isinstance(hw, dict) else []
    text = " ".join(str(name) for name in names).casefold()
    vendors: set[str] = set()
    if any(token in text for token in ("nvidia", "geforce", "rtx", "gtx")):
        vendors.add("nvidia")
    if any(token in text for token in ("amd", "radeon", "rx ")):
        vendors.add("amd")
    if any(token in text for token in ("intel arc", "arc graphics")):
        vendors.add("intel_arc")
    return vendors


def get_recommendations(
    hw: dict[str, Any] | None = None,
    windows11: bool = False,
) -> list[dict[str, Any]]:
    """Return general and GPU-specific items, with Windows 11-only items gated."""
    items = []
    for item in GENERAL:
        if item.get("windows11_only") and not windows11:
            continue
        items.append(dict(item))

    gpu_names = (hw.get("gpus") or []) if isinstance(hw, dict) else []
    items = [item for item in items if not item.get("hybrid_only") or len(gpu_names) > 1]

    vendors = _gpu_vendors(hw)
    if "nvidia" in vendors:
        items.extend(dict(item) for item in NVIDIA)
    if "amd" in vendors:
        items.extend(dict(item) for item in AMD)

    return items


def get_excluded_tweaks() -> list[dict[str, str]]:
    return [dict(item) for item in EXCLUDED_TWEAKS]


def get_community_sources() -> list[dict[str, str]]:
    return [dict(item) for item in COMMUNITY_SOURCES]
