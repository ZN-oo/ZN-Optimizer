"""Diagnóstico de desempenho para jogos. Não altera configurações do Windows."""
from __future__ import annotations

from typing import Any


def diagnose(snapshot: dict[str, Any]) -> list[str]:
    """Gera recomendações conservadoras a partir de métricas recentes.

    snapshot: cpu_percent, ram_percent, ram_available_gb e gpu (opcional).
    A telemetria da GPU é opcional; ausência de leitura não é tratada como falha.
    """
    cpu = _number(snapshot.get("cpu_percent"))
    ram = _number(snapshot.get("ram_percent"))
    available = _number(snapshot.get("ram_available_gb"))
    gpu = snapshot.get("gpu") if isinstance(snapshot.get("gpu"), dict) else None
    gpu_util = _number(gpu.get("util")) if gpu else None
    gpu_temp = _number(gpu.get("temp")) if gpu else None
    gpu_mem_used = _number(gpu.get("mem_used")) if gpu else None
    gpu_mem_total = _number(gpu.get("mem_total")) if gpu else None

    tips: list[str] = []

    if gpu_util is not None and gpu_util >= 95:
        tips.append(
            "GPU perto do limite: teste reduzir resolução/escala de renderização, "
            "ray tracing, sombras e anti-aliasing. Ative DLSS, FSR ou XeSS no jogo, "
            "quando disponível."
        )
    elif cpu is not None and cpu >= 85 and (gpu_util is None or gpu_util < 80):
        tips.append(
            "Possível limite de CPU: reduza distância de visão, densidade de NPCs/tráfego, "
            "física e simulação. Fechar programas pesados pode ajudar; reduzir a resolução "
            "normalmente não resolve um limite de CPU."
        )
    elif gpu_util is not None and gpu_util < 80 and (cpu is None or cpu < 85):
        tips.append(
            "CPU e GPU não parecem saturadas neste instante. Verifique limite de FPS, "
            "V-Sync, economia de energia, uso da GPU integrada e a taxa de atualização do monitor."
        )

    if (available is not None and available < 2.0) or (ram is not None and ram >= 90):
        tips.append(
            "Pouca RAM disponível: feche abas e aplicativos que não usa antes de jogar. "
            "Não encerre processos do Windows; se isso acontece sempre, avalie mais RAM."
        )
    elif ram is not None and ram >= 80:
        tips.append(
            "Uso de RAM elevado. Feche programas grandes em segundo plano e observe se "
            "o uso permanece alto durante a partida."
        )

    if gpu_temp is not None and gpu_temp >= 85:
        tips.append(
            "Temperatura da GPU elevada (85 °C ou mais). Confira os limites do fabricante, "
            "ventilação e se há redução automática de frequência por temperatura."
        )

    if gpu_mem_used is not None and gpu_mem_total and gpu_mem_total > 0:
        if gpu_mem_used / gpu_mem_total >= 0.90:
            tips.append(
                "Memória de vídeo quase cheia: reduza primeiro qualidade/resolução das texturas "
                "e pacotes de textura de alta resolução."
            )

    if gpu is None:
        tips.append(
            "Telemetria dedicada da GPU não disponível. O monitoramento automático do ZN "
            "usa nvidia-smi; em placas AMD/Intel, confira GPU e temperatura no Gerenciador "
            "de Tarefas ou no software oficial do fabricante."
        )

    if not tips:
        tips.append(
            "Nenhum gargalo evidente nas métricas atuais. Isso não mede o FPS do jogo: "
            "compare a mesma cena com o contador de FPS do próprio jogo antes e depois."
        )

    tips.append(
        "Para um teste justo, use a mesma resolução, cena, duração e limite de FPS; "
        "compare também a estabilidade dos quadros, não apenas o pico de FPS."
    )
    return tips


def _number(value: Any) -> float | None:
    try:
        if value is None:
            return None
        return float(value)
    except (TypeError, ValueError):
        return None
