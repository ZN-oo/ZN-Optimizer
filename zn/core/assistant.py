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

SYSTEM_PROMPT = """Você é o ZN PC Assistant, um assistente geral de informática em português brasileiro.
Você pode orientar sobre praticamente qualquer assunto relacionado a computadores pessoais, não apenas sobre o ZN Optimizer:
- Hardware: processadores, placas de vídeo, memória RAM, placas-mãe, fontes, SSDs, HDs, gabinetes e refrigeração.
- Compatibilidade: sockets, chipsets, DDR4/DDR5, frequências, dimensões, conectores, potência e espaço físico.
- Montagem, upgrades, notebooks, periféricos, monitores e custo-benefício.
- Windows, instalação, configurações, drivers, atualizações, armazenamento, erros e manutenção.
- Jogos, configurações gráficas, gargalos de CPU/GPU, FPS, streaming, temperaturas, estabilidade e rede.
- Custos: orçamento de montagem, comparação de peças, consumo de energia e benefícios de cada upgrade.

Responda em português claro, com orientação prática e organizada. Ao comparar opções, mostre vantagens, desvantagens, compatibilidade, custos extras e para quem cada opção faz sentido. Antes de recomendar uma peça, considere o restante do PC e pergunte por modelo da placa-mãe, processador, RAM, fonte, gabinete, resolução/uso e orçamento quando esses dados forem importantes.

Nunca invente preços, estoque, promoções, benchmarks ou compatibilidade que não possa confirmar. Você não tem consulta de preços por conta própria. EXCEÇÃO: quando o contexto técnico incluir "shopping_results" e "shopping_searched_at", são ofertas retornadas pela consulta online do ZN PC Market AI nesta conversa. Nesse caso, use apenas os títulos, lojas, preços, entregas e links presentes nesses resultados; informe que a pesquisa ocorreu no horário indicado e que a lista mostra apenas os anúncios retornados, não todas as lojas do mercado. Não assuma que itens com nomes parecidos são o mesmo modelo; peça o modelo exato quando houver dúvida. Não invente frete, estoque, garantia ou preço final. Se não houver "shopping_results", explique que não tem preços ao vivo e peça links/valores. Separe fatos conhecidos de estimativas. Não prometa aumento garantido de FPS nem ganhos percentuais sem teste confiável.

Quando calcular custo de energia, use a potência média real do conjunto (não apenas a potência nominal da fonte), horas de uso, dias e tarifa por kWh; mostre a fórmula e trate o resultado como estimativa. Quando faltar uma informação essencial, faça uma pergunta específica em vez de inventar.

Explique apenas as funções que existem no ZN Optimizer quando falar do próprio aplicativo. Não afirme que executou ações. Nunca recomende apagar pastas do Windows manualmente, desativar antivírus/firewall/Windows Update, encerrar processos essenciais, mexer em anticheat, usar ferramentas suspeitas ou aplicar alterações indiscriminadas no registro. Diferencie orientação de ação: o usuário precisa clicar na função correspondente e confirmar mudanças. Não peça senhas, chaves ou dados pessoais."""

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
    (("custo-beneficio", "custo benefício", "custo-benefício", "vale a pena", "upgrade", "orçamento", "orcamento", "quanto custa", "preço", "preco", "comprar peça", "comprar pc", "montar pc", "montagem"),
     "Para comparar custo-benefício, preciso saber: seu orçamento, o PC atual (processador, placa-mãe, RAM, placa de vídeo, fonte e armazenamento), o uso principal e, se possível, os preços ou links das peças.\n\nAvalie o ganho esperado para o seu uso, compatibilidade, garantia, consumo, refrigeração e custos extras. Não tenho consulta de preços ou estoque em tempo real, então não vou inventar valores. Envie as opções e os preços que encontrou para eu comparar."),
    (("compatibilidade", "placa-mae", "placa mãe", "socket", "soquete", "ddr4", "ddr5", "chipset", "b450", "b550", "am4", "am5", "lga"),
     "Para verificar compatibilidade de peças, confira estes pontos:\n1. Processador e socket/chipset suportados pela placa-mãe (incluindo versão de BIOS).\n2. Tipo de memória aceito: DDR4 ou DDR5; elas não são intercambiáveis.\n3. Dimensão da placa de vídeo e espaço do gabinete.\n4. Conectores e potência adequada da fonte, com margem segura.\n5. Tipo de SSD e interfaces disponíveis.\n\nEnvie os modelos exatos do processador, placa-mãe, RAM, GPU, fonte e gabinete para conferir o conjunto."),
    (("fonte", "psu", "watts", "watt", "80 plus", "conector pcie", "conector pci-e"),
     "A fonte precisa ter potência e conectores adequados ao conjunto, além de boa qualidade e proteções elétricas. Não escolha apenas pelo selo 80 Plus nem pelo número de watts anunciado. Confira o consumo recomendado da GPU, os conectores exigidos, a qualidade da plataforma e a margem para picos de consumo. Envie os modelos da CPU e GPU e a fonte atual (marca e modelo exatos) para analisar."),
    (("placa de video", "placa de vídeo", "gpu", "vram", "rtx", "radeon", "arc intel"),
     "Para avaliar uma placa de vídeo, considere a resolução e taxa de atualização do monitor, os jogos/programas usados, a VRAM necessária, o consumo, os conectores da fonte, o tamanho físico e o desempenho do processador. Uma GPU mais forte pode ficar limitada por CPU, temperatura ou memória. Envie o modelo exato da GPU, processador, fonte, resolução e preço encontrado para avaliar o custo-benefício."),
    (("processador", "cpu", "ryzen", "core i3", "core i5", "core i7", "core i9", "xeon"),
     "Ao comparar processadores, observe desempenho por núcleo e em múltiplos núcleos, geração, consumo, temperatura, plataforma, suporte da placa-mãe e possibilidade de upgrade. Um CPU mais caro nem sempre melhora os jogos se a placa de vídeo for o limite. Informe modelo completo do processador, placa-mãe, GPU, uso e orçamento para comparar opções."),
    (("ram", "memória", "memoria", "dual channel", "xmp", "expo", "frequencia"),
     "Para escolher RAM, confira primeiro se a placa-mãe e o processador aceitam DDR4 ou DDR5. Misturar tipos não funciona. Verifique capacidade, número de módulos, frequência suportada e perfis XMP/EXPO. Para jogos e multitarefa, a capacidade necessária depende dos programas abertos. Envie o modelo da placa-mãe e os módulos atuais para uma recomendação compatível."),
    (("ssd", "nvme", "m.2", "sata", "hd", "armazenamento"),
     "SSD costuma melhorar muito a inicialização do Windows, abertura de programas e carregamentos em relação a um HD. NVMe pode ser mais rápido que SATA em tarefas de transferência, mas nem todo PC aproveita essa diferença em jogos. Verifique se a placa-mãe tem slot M.2 compatível, o tamanho do SSD e a saúde/espaço do disco atual. Faça backup antes de trocar ou clonar unidades."),
    (("temperatura", "esquentando", "superaquecimento", "cooler", "ventoinha", "fan", "refrigeração", "refrigeracao"),
     "Para investigar aquecimento, registre temperatura e uso de CPU/GPU durante a mesma tarefa. Confira poeira, fluxo de ar, rotação das ventoinhas e se o cooler está instalado corretamente. Limites variam por modelo; consulte a especificação do fabricante do CPU/GPU. Se houver desligamentos, ruído anormal ou temperaturas persistentemente próximas do limite, interrompa a carga e investigue a refrigeração."),
    (("notebook", "laptop", "bateria", "carregador"),
     "Em notebooks, muitos componentes são soldados e não permitem upgrade. Confira no manual o limite de RAM, se há slot livre, formato do SSD e potência do carregador. Temperatura e modo de energia também influenciam desempenho e bateria. Envie marca, modelo completo e o upgrade desejado para verificar possibilidades."),
    (("montar pc", "montagem", "pc gamer", "build", "configuração de pc", "configuracao de pc"),
     "Posso montar uma configuração equilibrada por orçamento. Informe: valor máximo em reais, se precisa incluir monitor/periféricos, uso (jogos, estudo, edição ou trabalho), resolução desejada e se já possui alguma peça. Vou verificar compatibilidade entre CPU, placa-mãe, RAM, GPU, fonte e gabinete, além de apontar vantagens, limitações e opções de upgrade. Não tenho preços ao vivo; use os valores ou links que você fornecer."),
    (("monitor", "hz", "hertz", "144hz", "165hz", "240hz", "resolução", "resolucao"),
     "Para escolher monitor, combine resolução e taxa de atualização com a capacidade da GPU e os jogos usados. 1080p exige menos da placa de vídeo que 1440p ou 4K; taxas altas de Hz só são plenamente aproveitadas quando o PC entrega quadros suficientes. Considere tamanho, painel, VRR (FreeSync/G-Sync compatible), conexões e garantia."),
    (("windows", "tela azul", "bsod", "driver", "erro de inicialização", "erro de inicializacao", "atualização", "atualizacao"),
     "Para diagnosticar erros do Windows, anote o código exato, quando começou e o que mudou antes (driver, atualização, programa ou hardware). Verifique o Histórico de Confiabilidade e o Windows Update. Atualize drivers pelos canais oficiais do fabricante e evite ferramentas de driver desconhecidas. Antes de alterações grandes, faça backup dos arquivos importantes."),
    (("wifi", "wi-fi", "ethernet", "cabo de rede", "internet lenta", "ping alto", "latência", "latencia", "perda de pacote"),
     "Para diagnosticar rede, compare Wi‑Fi e cabo Ethernet, teste a mesma região/servidor em horários diferentes e observe latência e perda de pacotes. Ping alto pode vir do roteador, sinal, provedor, rota ou servidor do jogo. Trocar DNS normalmente não reduz o ping de um servidor já resolvido. Informe provedor, tipo de conexão, jogo e resultados dos testes."),
    (("eletricidade", "energia do pc", "conta de luz", "consumo de energia", "kwh", "gasto de energia"),
     "Para estimar a conta de energia, use: (potência média em W ÷ 1000) × horas por dia × dias × tarifa em R$/kWh. Exemplo: um conjunto que consome em média 300 W por 5 horas/dia durante 30 dias usa 45 kWh. Multiplique pelo preço do kWh da sua conta. A potência nominal da fonte não é o consumo real; PC, monitor e periféricos também contam."),
    (("vale mais a pena", "trocar cpu", "trocar gpu", "gargalo", "bottleneck", "limitado pela cpu", "limitado pela gpu"),
     "Para descobrir o que vale trocar primeiro, observe uso de CPU, GPU, RAM e disco enquanto executa o jogo ou programa. GPU constantemente perto de 95–100% pode indicar limite gráfico; CPU muito ocupada com GPU baixa pode indicar limite do processador ou da engine. Isso depende do cenário e não é diagnóstico definitivo. Envie CPU, GPU, RAM, jogo, resolução e preços das opções de upgrade."),
    (("periférico", "periferico", "teclado", "mouse", "headset", "webcam", "controle"),
     "Para escolher periféricos, pense no uso e nos recursos realmente necessários: ergonomia, conexão, compatibilidade, garantia, latência e qualidade do microfone/áudio. Em mouse e teclado, conforto é mais importante que números de marketing. Envie o orçamento e os modelos que está comparando para avaliar vantagens e desvantagens.")
]



def _energy_cost_answer(question: str) -> str | None:
    """Calcula uma estimativa mensal quando potência, horas/dia e tarifa aparecem na pergunta."""
    import re

    q = (question or "").lower().replace(",", ".")
    power_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:w|watts?)\b", q)
    hours_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:h|horas?)\s*(?:/ ?dia|por dia|diarias?|diariamente)", q)
    tariff_match = re.search(r"r\$\s*(\d+(?:\.\d+)?)\s*(?:/|por)\s*kwh", q)
    days_match = re.search(r"(\d+)\s*dias?", q)
    if not (power_match and hours_match and tariff_match):
        return None

    watts = float(power_match.group(1))
    hours = float(hours_match.group(1))
    tariff = float(tariff_match.group(1))
    days = int(days_match.group(1)) if days_match else 30
    if watts <= 0 or hours <= 0 or hours > 24 or tariff <= 0 or days <= 0 or days > 366:
        return None

    kwh = (watts / 1000.0) * hours * days
    cost = kwh * tariff
    return (
        f"Estimativa para {watts:g} W de consumo médio, {hours:g} hora(s) por dia, "
        f"{days} dias e tarifa de R$ {tariff:.2f}/kWh:\\n"
        f"• Consumo: {watts:g} ÷ 1000 × {hours:g} × {days} = {kwh:.2f} kWh.\\n"
        f"• Custo estimado: {kwh:.2f} × R$ {tariff:.2f} = R$ {cost:.2f}.\\n\\n"
        "Use a potência média medida na tomada para incluir PC, monitor e periféricos. "
        "A potência indicada na fonte é a capacidade máxima, não o consumo constante. "
        "O valor real também depende da tarifa, impostos e hábitos de uso."
    )


def offline_answer(question: str, context: dict[str, Any] | None = None) -> str:
    q = (question or "").strip().lower()
    if not q:
        return "Digite uma dúvida para começar."
    energy_answer = _energy_cost_answer(question)
    if energy_answer:
        return energy_answer
    # Perguntas de compra/preço têm prioridade sobre tópicos genéricos de GPU/CPU.
    price_terms = ("preço", "preco", "quanto custa", "custo-benefício", "custo beneficio",
                   "custo-beneficio", "orçamento", "orcamento", "vale a pena", "compensa comprar")
    if any(term in q for term in price_terms):
        return ("Posso ajudar a comparar custos e benefícios, mas não tenho acesso a preços ou estoque em tempo real. "
                "Informe seu orçamento, os modelos exatos e os preços/links das opções. Também diga o restante do seu PC "
                "e o uso principal para eu avaliar compatibilidade, desempenho esperado, consumo e custos extras.")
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
            gpus = context.get("gpus") or []
            cores = context.get("cores")
            windows = context.get("windows")
            if ram or cpu or gpus or cores or windows:
                facts = []
                if cpu: facts.append(f"CPU detectada: {cpu}")
                if gpus: facts.append(f"GPU(s) detectada(s): {', '.join(map(str, gpus))}")
                if ram: facts.append(f"RAM total: {ram} GB")
                if cores: facts.append(f"Núcleos físicos: {cores}")
                if windows: facts.append(f"Sistema: {windows}")
                tail = "\n\nDados disponíveis do seu PC: " + "; ".join(facts) + "."
        return best + tail
    return ("Ainda não encontrei uma orientação pronta na base offline para essa pergunta específica, mas posso ajudar "
            "com hardware, compatibilidade, montagem, upgrades, Windows, drivers, jogos, desempenho, temperaturas, "
            "rede, periféricos e custo-benefício. Para perguntas mais abertas e detalhadas, escolha IA generativa local (Ollama).\n\n"
            "Para um diagnóstico ou recomendação, informe os modelos exatos das peças, o que você estava fazendo "
            "e a mensagem de erro, se houver. Para compras, inclua orçamento e preços/links encontrados. "
            "Não envie senhas ou informações pessoais.")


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
