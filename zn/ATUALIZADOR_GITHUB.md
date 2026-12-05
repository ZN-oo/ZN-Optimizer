# Atualizações do ZN Optimizer

A versão 1.1.1 inclui a página **Atualizações** no menu lateral, dentro da seção **Sistema**. O menu lateral é rolável para manter todas as opções acessíveis em telas menores. O repositório padrão já está configurado para `ZN-oo/ZN-Optimizer`.

## Instalar esta versão pela primeira vez

A versão instalada anteriormente não tem o código da página Atualizações. Por isso, esta correção precisa ser instalada manualmente uma vez.

1. No Windows 10/11, execute `build_installer.bat` (Python 3.10+ e Inno Setup 6 necessários).
2. O arquivo gerado será `dist/installer/ZN_Optimizer_Setup_1.1.1.exe`.
3. Execute o Setup e instale por cima da versão anterior. As preferências em `%APPDATA%\ZN` são preservadas.
4. Abra o ZN e localize **Atualizações** na seção **Sistema** do menu lateral.
5. O campo GitHub já virá preenchido com `ZN-oo/ZN-Optimizer`; clique em **Salvar configuração** e depois **VERIFICAR AGORA**.

## Publicar a primeira Release

O repositório público `ZN-oo/ZN-Optimizer` já existe, mas ainda precisa receber uma Release. Depois de gerar o instalador 1.1.1, crie uma Release com a tag `v1.1.1` e anexe:

- `ZN_Optimizer_Setup_1.1.1.exe`
- `SHA256SUMS.txt`

O atualizador verifica os arquivos e o hash SHA-256 antes de permitir a instalação.

## Publicar versões futuras

1. Altere `APP_VERSION` em `core/updater.py` e `MyAppVersion` em `installer/ZN_Optimizer.iss` para a mesma nova versão (por exemplo `1.1.2`).
2. Execute `build_installer.bat`.
3. Publique a GitHub Release com a tag correspondente (por exemplo `v1.1.2`).
4. Anexe o instalador `ZN_Optimizer_Setup_1.1.2.exe` e o `SHA256SUMS.txt` gerado.

O repositório deve permanecer público para consulta sem token. A aplicação não contém token ou segredo do GitHub.
