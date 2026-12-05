"""Assistente de ajuda local do ZN Optimizer.

Modo offline: respostas guiadas por uma base de conhecimento do próprio app.
Modo Ollama: geração local via servidor Ollama em localhost, sem enviar dados para nuvem.
"""
from __future__ import annotations

import json
import urllib.request
import urllib.error
from urllib.parse import urlsplit
from typing import Any

SYSTEM_PROMPT = """Você é a Central de Ajuda do ZN Optimizer, aplicativo Windows em português brasileiro.
Responda em português claro, de forma prática e organizada. Explique apenas funções compatíveis
com o ZN Optimizer: painel/monitoramento, limpeza revisada pelo usuário, Game Booster com perfis
para FiveM/Free Fire e jogos, processos, papel de parede do app/Windows e restauração.
Não afirme que executou ações. Nunca recomende apagar pastas do Windows manualmente, desativar
antivírus/firewall/Windows Update, encerrar processos essenciais, mexer em anticheat, fazer
alterações de registro indiscriminadas ou prometer aumento garantido de FPS/ping. Diferencie
orientação de ação: o usuário precisa clicar na função correspondente e confirmar mudanças.
Quando faltar informação, faça uma pergunta específica. Não invente medições nem sensores."""

_KB = [
    (("lento", "travando", "travamento", "demorando", "devagar", "desempenho", "otimizar pc", "pc pesado"),
     "Para investigar lentidão:\n1. Abra Dashboard e observe CPU, RAM e armazenamento durante a lentidão.\n2. Em Processos, ordene pelo consumo de CPU/RAM e confira qual aplicativo está usando mais recursos.\n3. Em Limpeza, analise os temporários e revise a lista antes de remover.\n4. Confira se o disco do Windows está quase cheio.\n5. Reinicie o PC se ele estiver ligado há muito tempo.\nA Central não aplica mudanças sem sua confirmação. Me diga se a lentidão acontece ao iniciar o Windows, ao abrir programas ou durante jogos."),
    (("ram", "memoria", "memória"),
     "Para verificar a RAM, veja o cartão Memória no Dashboard. Em Processos, confira quais aplicativos mais consomem memória. Feche apenas aplicativos que reconhece e não precisa usar; não finalize processos do Windows. O ZN evita métodos artificiais de 'liberar RAM' que podem piorar o desempenho."),
    (("cpu", "processador", "100%"),
     "No Dashboard, acompanhe CPU Usage. Abra Processos para identificar os aplicativos com maior consumo. Um pico curto pode ser normal; compare o uso em repouso e durante a tarefa. Não finalize processos essenciais. Se indicar o nome do processo e quando ocorre o pico, posso orientar melhor."),
    (("disco", "armazenamento", "espaço", "cheio", "ssd", "hd"),
     "Confira o cartão Armazenamento no Dashboard e use Limpeza para analisar arquivos temporários. Revise os itens antes de excluir. Para liberar espaço, priorize arquivos pessoais que você reconhece e já salvou em backup. Não apague manualmente WinSxS, System32 ou pastas de aplicativos desconhecidas."),
    (("limpeza", "temporario", "temporário", "cache", "lixo"),
     "Abra Limpeza e clique em Analisar. O ZN mostra categorias e tamanhos encontrados. Marque somente o que deseja remover e use Limpar selecionados. Feche navegadores antes de limpar seus caches. Preserve cookies/sessões quando quiser continuar conectado aos sites."),
    (("fivem", "gta rp", "gta v", "gtav"),
     "No Game Booster, selecione FiveM e gere o perfil com base no hardware detectado. Confira as recomendações de qualidade gráfica e os processos em segundo plano. Não apague a pasta inteira do FiveM/GTA V nem remova mods ou arquivos de servidores. A limpeza de cache deve ser seletiva e revisada."),
    (("free fire", "freefire", "bluestacks", "ldplayer", "gameloop", "emulador"),
     "No Game Booster, selecione Free Fire (emulador). Primeiro confirme qual emulador está instalado. Use as recomendações de CPU, RAM, resolução e FPS compatíveis com seu hardware. Evite ferramentas que alterem memória do jogo, anticheat ou ofereçam vantagem indevida."),
    (("jogo", "game booster", "fps", "perfil", "valorant", "fortnite", "minecraft"),
     "Abra Game Booster, pesquise o jogo e selecione-o para gerar um perfil. Escolha Seguro, Equilibrado ou Desempenho e revise as alterações listadas. O resultado depende do hardware, da versão do jogo e das configurações; não há aumento de FPS garantido. Para um perfil mais preciso, informe o jogo, processador, placa de vídeo e RAM."),
    (("papel de parede", "wallpaper", "fundo", "imagem de fundo"),
     "A página Papel de parede tem duas opções diferentes: Fundo do aplicativo altera a imagem atrás das telas do ZN; Papel de parede do Windows altera a área de trabalho. Para o fundo do app, escolha uma imagem e ajuste o escurecimento. Se não aparecer, confirme que o arquivo é PNG/JPG e reinicie o aplicativo para verificar se a preferência foi salva."),
    (("internet", "ping", "latencia", "latência", "rede", "dns"),
     "Use Network/diagnóstico de rede, quando disponível, para medir ping e conectividade. Limpar DNS pode ajudar em alguns problemas de resolução, mas normalmente não reduz a latência do servidor de jogo. Ping depende também do provedor, da rota e da região do servidor."),
    (("driver", "drivers", "placa de video", "placa de vídeo", "nvidia", "amd", "intel"),
     "Confirme o modelo exato da placa de vídeo em Hardware/System Details e procure drivers no site oficial do fabricante ou pelo aplicativo oficial. Evite instaladores de terceiros desconhecidos. Antes de atualizar, feche jogos e crie um ponto de restauração do Windows quando disponível."),
    (("restaurar", "desfazer", "backup", "ponto de restauração", "reverter"),
     "Antes de aplicar mudanças, leia o resumo e confirme apenas o que entende. Para desfazer um perfil de otimização, use a opção de restaurar/reverter na área correspondente, quando disponível. Mudanças do Windows podem exigir ponto de restauração. Arquivos apagados não são sempre recuperáveis; revise a limpeza antes de confirmar."),
    (("erro", "não funciona", "nao funciona", "falha", "abriu", "crash", "fecha"),
     "Vamos diagnosticar. Anote a mensagem exata do erro, em qual página acontece e o que você clicou imediatamente antes. Feche e reabra o ZN; se continuar, confira o arquivo de log na pasta de dados do aplicativo. Não envie senhas, chaves de API ou dados pessoais no chat."),
    (("ajuda", "o que você faz", "o que voce faz", "como funciona", "olá", "oi", "ola"),
     "Olá! Sou a Central de Ajuda do ZN Optimizer. Posso orientar sobre Dashboard, limpeza, memória, processos, Game Booster, FiveM, Free Fire, papel de parede, drivers, rede e restauração. Pergunte o que está acontecendo ou escolha um dos exemplos rápidos."),
]


def offline_answer(question: str, context: dict[str, Any] | None = None) -> str:
    q = (question or "").strip().lower()
    if not q:
        return "Digite uma dúvida para começar."
    # Busca por intenção com correspondência de palavras/expressões.
    best = None
    best_score = 0
    for terms, answer in _KB:
        score = sum(1 for term in terms if term in q)
        if score > best_score:
            best, best_score = answer, score
    if best:
        tail = ""
        if context:
            ram = context.get("ram_total_gb")
            cpu = context.get("cpu")
            if ram or cpu:
                facts = []
                if cpu: facts.append(f"CPU detectada: {cpu}")
                if ram: facts.append(f"RAM total: {ram} GB")
                tail = "\n\nDados disponíveis do seu PC: " + "; ".join(facts) + "."
        return best + tail
    return ("Ainda não encontrei uma orientação específica para essa pergunta. Posso ajudar com limpeza, "
            "RAM/CPU, processos, FiveM, Free Fire, outros jogos, papel de parede, internet, drivers e restauração.\n\n"
            "Conte: o que você tentou fazer, o que aconteceu e qual mensagem apareceu. Não envie senhas "
            "ou informações pessoais.")


def ollama_answer(question: str, context: dict[str, Any] | None = None,
                  endpoint: str = "http://127.0.0.1:11434/api/chat", model: str = "qwen2.5:3b",
                  timeout: int = 90, history: list[dict[str, str]] | None = None) -> str:
    """Envia pergunta somente a um servidor Ollama local (localhost)."""
    endpoint = (endpoint or "").strip()
    parsed = urlsplit(endpoint)
    if parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost"} or parsed.username or parsed.password:
        raise ValueError("Por segurança, a IA local só aceita Ollama em localhost (127.0.0.1 ou localhost), sem credenciais.")
    if parsed.path not in ("/api/chat", ""):
        raise ValueError("O endereço deve apontar para o endpoint local /api/chat do Ollama.")
    messages = [{"role": "system", "content": SYSTEM_PROMPT + "\nContexto técnico não sensível do PC: " + json.dumps(context or {}, ensure_ascii=False)}]
    for item in (history or [])[-10:]:
        role = item.get("role")
        content = item.get("content")
        if role in ("user", "assistant") and isinstance(content, str) and content.strip():
            messages.append({"role": role, "content": content[:4000]})
    messages.append({"role": "user", "content": question.strip()})
    payload = {
        "model": model.strip() or "qwen2.5:3b",
        "stream": False,
        "messages": messages,
        "options": {"temperature": 0.3},
    }
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(endpoint, data=data, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise RuntimeError("Não consegui conectar ao Ollama local. Abra o Ollama e confirme se o modelo foi baixado. Detalhe: " + str(exc)) from exc
    answer = (result.get("message") or {}).get("content", "").strip()
    if not answer:
        raise RuntimeError("O Ollama respondeu sem texto. Confira o modelo selecionado.")
    return answer


def ask(question: str, mode: str = "offline", context: dict[str, Any] | None = None,
        endpoint: str = "http://127.0.0.1:11434/api/chat", model: str = "qwen2.5:3b",
        history: list[dict[str, str]] | None = None) -> dict[str, str]:
    if mode == "ollama":
        return {"answer": ollama_answer(question, context, endpoint, model, history=history), "mode": "IA local (Ollama)"}
    return {"answer": offline_answer(question, context), "mode": "Ajuda integrada (offline)"}
