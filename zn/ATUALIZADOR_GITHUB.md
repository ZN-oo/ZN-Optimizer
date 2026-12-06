# Atualizações do ZN Optimizer

A versão atual do código-fonte é **1.2.0**. O repositório público padrão é
`ZN-oo/ZN-Optimizer`.

## Gerar o instalador correto no Windows

1. Use Windows 10/11 com Python 3.10+ e Inno Setup 6 instalados.
2. Extraia este projeto e abra a pasta `zn`.
3. Execute `build_installer.bat`.
4. O instalador será criado em `dist/installer/` com o nome
   `ZN_Optimizer_Setup_1.2.0.exe`.
5. O mesmo processo gera `dist/installer/SHA256SUMS.txt`, contendo o SHA-256
   do instalador com o nome exato do arquivo.

## Publicar a primeira Release compatível com o atualizador

A Release `v1.2.0` existente deve conter os dois assets abaixo para ser reconhecida
pelo atualizador:

- `ZN_Optimizer_Setup_1.2.0.exe`
- `SHA256SUMS.txt`

O executável portátil `ZN.Optimizer.exe` ou `ZN Optimizer.exe` não substitui
o instalador Setup. O atualizador só aceita arquivos com o padrão
`ZN_Optimizer_Setup_<versão>.exe`.

Para corrigir uma Release já publicada, gere o Setup com o script acima e
edite a Release `v1.2.0` no GitHub: remova o asset antigo `ZN.Optimizer.exe`
(se desejar) e anexe o Setup e o `SHA256SUMS.txt` gerado pelo build.

## Publicar versões futuras

1. Altere `APP_VERSION` em `core/updater.py` e `MyAppVersion` em
   `installer/ZN_Optimizer.iss` para a mesma nova versão.
2. Execute `build_installer.bat`.
3. Crie uma GitHub Release com a tag correspondente, por exemplo `v1.2.1`.
4. Anexe o instalador `ZN_Optimizer_Setup_1.1.3.exe` e o
   `SHA256SUMS.txt` gerado no mesmo build.

O repositório deve permanecer público para consultas sem token. Nunca coloque
tokens, senhas ou dados pessoais no repositório.


## Versão 1.2.0 — Laboratório FPS

A versão 1.2.0 adiciona a página Laboratório FPS, diagnósticos orientativos de CPU/GPU/RAM, acesso às configurações oficiais de jogos do Windows, comparação manual de FPS e prioridade de processo mais conservadora. A limpeza automática de cache de jogos não é mais incluída no perfil recomendado.

Para publicar a versão:
- Tag da Release: `v1.2.0`
- Instalador: `ZN_Optimizer_Setup_1.2.0.exe`
- Hashes: `SHA256SUMS.txt` gerado pelo `build_installer.bat`


## Build e Release automáticos

O repositório possui o workflow `.github/workflows/release.yml`. Ele executa os testes, compila o EXE e o Setup em Windows, gera o SHA-256 e publica os dois arquivos na Release.

Para a primeira publicação ou para iniciar uma versão sem criar uma tag manualmente:
1. Abra **Actions** no GitHub.
2. Selecione **Build and publish ZN Optimizer**.
3. Clique em **Run workflow**, escolha `main` e informe a versão exata configurada em `core/updater.py` e `installer/ZN_Optimizer.iss`.
4. O workflow cria/atualiza a Release e anexa o Setup e o SHA256SUMS.txt.

Também é possível disparar o workflow enviando uma tag `vX.Y.Z`.
