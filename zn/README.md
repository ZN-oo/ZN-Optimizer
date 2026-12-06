# ZN Optimizer

Aplicativo desktop para Windows 10/11, feito com Python, PySide6 e psutil.

## Executar pelo código-fonte

1. Instale Python 3.10 ou superior.
2. Abra o Prompt de Comando na pasta `zn`.
3. Instale as dependências:

   ```bat
   py -m pip install -r requirements.txt
   ```

4. Inicie o aplicativo:

   ```bat
   py main.py
   ```

## Criar o executável

No Windows, dê dois cliques em `build.bat` ou execute-o pelo Prompt de Comando. O PyInstaller criará o executável na pasta `dist`.

## O que foi atualizado nesta versão

- Identidade visual escura em vermelho e roxo.
- Menu lateral reorganizado e compacto.
- Barra superior com uso de CPU, RAM e tempo ligado.
- Dashboard reorganizado no estilo da imagem de referência.
- Cartões de RAM livre, uptime, memória e armazenamento.
- Painéis de CPU Usage, System Details, Updates e System Protection.
- Cartões de perfis de jogos para FiveM, Free Fire e Valorant.
- Indicadores do dashboard ligados a dados do Windows/psutil e aos sensores disponíveis.
- Páginas existentes de limpeza, Game Booster, processos e papel de parede preservadas.

## Observações

- O monitoramento de temperatura/uso de GPU depende dos sensores e drivers disponíveis. A leitura atual via `nvidia-smi` é específica para placas NVIDIA.
- A otimização por jogo apresenta recomendações com base no hardware detectado; não promete ganhos fixos de FPS.
- Algumas operações do Windows podem exigir execução como administrador.
- O executável deve ser compilado no Windows para gerar um `.exe` Windows.


## Correção do papel de parede

- O fundo personalizado do aplicativo agora aparece atrás das páginas e dos painéis, pois as áreas centrais e as viewports foram configuradas para transparência.
- A imagem e o nível de escurecimento ficam salvos em `%APPDATA%\ZN\state.json` e são recarregados ao iniciar o programa.
- A opção de fundo do aplicativo foi diferenciada da opção de papel de parede da área de trabalho do Windows.
- A troca do papel de parede do Windows usa a API `SystemParametersInfoW` com parâmetros Unicode explicitamente tipados e restaura o estilo anterior ao desfazer.

## Testes automatizados

No Windows, com as dependências instaladas, execute:

```bat
py tests\run_five_passes.py
```

O script executa cinco passagens de testes offline para sintaxe/estrutura visual, hardware, perfis de jogos, persistência do papel de parede do aplicativo, aplicação/desfazer de perfil, métricas do sistema, segurança de limpeza e alteração/restauração do papel de parede do Windows (API simulada).

**Limitação do teste neste pacote:** a alteração do papel de parede da área de trabalho é exercitada com uma API Win32 simulada. O funcionamento visual final deve ser conferido no Windows com PySide6 instalado; este ambiente de desenvolvimento não disponibiliza PySide6 nem a área de trabalho do Windows.

## Central de Ajuda com IA

O menu **Central de Ajuda IA** oferece dois modos:

- **Ajuda integrada (offline):** responde imediatamente às dúvidas mais comuns do ZN Optimizer (limpeza, RAM, CPU, jogos, FiveM, Free Fire, papel de parede, rede, drivers e restauração). Funciona sem internet e sem chave/API paga.
- **IA generativa local (Ollama):** permite usar um modelo de linguagem instalado no próprio computador. Instale o Ollama para Windows, baixe um modelo (por exemplo, `ollama pull qwen2.5:3b`), deixe o serviço aberto e selecione o modo Ollama no ZN. O endereço padrão é `http://127.0.0.1:11434/api/chat` e o modelo padrão é `qwen2.5:3b`.

A conexão generativa é restrita a `localhost`/`127.0.0.1`: as perguntas e o contexto técnico limitado do PC são enviados apenas ao serviço Ollama local configurado. O aplicativo não envia esse contexto para uma API de nuvem. Se Ollama não estiver instalado ou iniciado, volte para **Ajuda integrada (offline)**.

A Central de Ajuda orienta o usuário, mas não executa ações de limpeza, encerramento de processos ou alterações do Windows por conta própria. Sempre revise e confirme operações nas páginas correspondentes. Não compartilhe senhas, chaves ou dados pessoais no chat.

### Testes da Central de Ajuda

Execute:

```bat
py -m unittest discover -s tests -p "test_*.py" -v
```

Os testes cobrem respostas offline, tópicos conhecidos, perguntas desconhecidas, bloqueio de endpoints externos, resposta Ollama simulada e presença da página na navegação.

## Logo oficial ZN Optimizer

A arte enviada foi integrada ao aplicativo em três usos:

- Logo horizontal no topo do menu lateral.
- Ícone da janela e da barra de tarefas do Windows.
- Ícone incorporado ao executável gerado pelo `build.bat`.

Os arquivos originais e derivados ficam em `assets/`: `zn_optimizer_logo_full.webp`, `zn_optimizer_wordmark.png`, `zn_optimizer_icon.png` e `zn_optimizer.ico`. O carregamento usa um caminho compatível com execução pelo código-fonte e com o pacote PyInstaller.


## Avatar e barra de título escura

- A arte de personagem enviada pelo usuário foi adicionada como `assets/zn_optimizer_mascot.png` e substitui a imagem horizontal anterior no topo da barra lateral. O avatar aparece ao lado da marca textual ZN Optimizer para manter boa leitura no menu estreito.
- No Windows, a janela solicita o modo escuro nativo do DWM e define a cor da legenda como preto, com texto branco, mantendo os botões nativos de minimizar, maximizar e fechar. A configuração é aplicada quando a janela aparece.
- A API de título escuro depende da versão do Windows. Em versões que não oferecem suporte aos atributos de cor do DWM, o aplicativo continua funcionando normalmente com a barra de título gerenciada pelo sistema.


## Central de atualizações
A opção **Atualizações** aparece no menu lateral, dentro da seção **Sistema**. O menu agora é rolável para que a opção permaneça acessível em janelas menores. O repositório padrão é `ZN-oo/ZN-Optimizer`; a primeira Release precisa incluir `ZN_Optimizer_Setup_1.1.1.exe` e `SHA256SUMS.txt`.


## Versão 1.1.2
- Janela personalizada de aviso de Release inexistente, usando a arte `assets/update_not_found.webp`.
- Botões invisíveis e clicáveis sobre as áreas OK e fechar da arte.


## Versão 1.2.0 — ZN FPS Lab

- Nova página **Laboratório FPS** com monitoramento de CPU e RAM e, quando o driver NVIDIA fornece sensores via `nvidia-smi`, uso/temperatura/VRAM da GPU.
- Diagnóstico orientativo para possíveis limites de CPU, GPU, RAM e memória de vídeo.
- Abre as páginas oficiais de Configurações do Windows para Modo de Jogo, preferência de GPU por aplicativo e Capturas.
- Comparação manual de FPS antes/depois usando o contador do próprio jogo.
- O Game Booster usa prioridade **Acima do normal**, em vez de prioridade Alta.
- A limpeza automática do cache do jogo foi removida do perfil recomendado; caches podem precisar ser recriados e provocar carregamentos iniciais mais lentos.
- A recomendação de plano Alto desempenho informa o custo de consumo/temperatura; o usuário continua escolhendo e pode desfazer.

### Limitações e interpretação

O Laboratório não mede FPS universalmente dentro de todos os jogos. CPU e RAM são métricas do sistema; a leitura dedicada da GPU integrada atualmente usa `nvidia-smi` e, portanto, não fornece telemetria equivalente em todas as placas AMD/Intel. Use o contador do jogo e compare a mesma cena, resolução, duração e configurações antes/depois. Nenhum ajuste garante aumento fixo de FPS.

### Referências oficiais consultadas

- Microsoft — otimizações para jogos em janela e preferência de GPU por aplicativo: https://support.microsoft.com/pt-br/windows/hardware/display-graphics/optimizations-for-windowed-games-in-windows-11
- Microsoft — dicas para melhorar o desempenho do Windows: https://support.microsoft.com/en-us/windows/experience/performance-optimization/tips-to-improve-pc-performance-in-windows
- NVIDIA — drivers GeForce Game Ready: https://www.nvidia.com/pt-br/geforce/game-ready-drivers/
- AMD — Radeon Super Resolution e relação com FSR: https://www.amd.com/pt/products/software/adrenalin/radeon-super-resolution.html

Execute a suíte local com `py -m unittest discover -s tests -p "test_*.py" -v`.


## Compilação e publicação automáticas pelo GitHub Actions

O workflow `.github/workflows/release.yml` compila o aplicativo em um runner Windows do GitHub, executa os testes, instala o Inno Setup 6, gera o instalador e o `SHA256SUMS.txt`, e publica os dois arquivos na Release.

Para publicar manualmente uma versão sem compilar no computador local:
1. Abra a aba **Actions** do repositório.
2. Selecione **Build and publish ZN Optimizer**.
3. Clique em **Run workflow**, escolha a branch `main` e informe a versão correspondente a `APP_VERSION` e `MyAppVersion`.
4. Aguarde o workflow terminar. A Release será criada/atualizada automaticamente com o Setup e o checksum.

O workflow também aceita o envio de uma tag `vX.Y.Z` para automatizar futuras compilações. Ele interrompe a execução se a versão solicitada, a versão do atualizador e a versão do instalador forem diferentes.
