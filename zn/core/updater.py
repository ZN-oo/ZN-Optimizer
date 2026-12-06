"""Atualizador seguro do ZN Optimizer via GitHub Releases.

Requer uma release pública com dois assets:
  - ZN_Optimizer_Setup_<versao>.exe
  - SHA256SUMS.txt (hash SHA-256 do instalador)
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

APP_VERSION = "1.2.8"
USER_AGENT = "ZN-Optimizer-Updater/1.1"
ALLOWED_DOWNLOAD_HOSTS = {
    "github.com",
    "release-assets.githubusercontent.com",
    "objects.githubusercontent.com",
}


class UpdateError(RuntimeError):
    pass


def _version_tuple(value: str) -> tuple[int, ...]:
    """Converte tags como v1.2.3 em tupla comparável."""
    match = re.search(r"(\d+)\.(\d+)\.(\d+)", str(value or ""))
    if not match:
        raise UpdateError(f"Versão inválida recebida: {value!r}")
    return tuple(int(part) for part in match.groups())


def _repo_name(repository: str) -> str:
    repository = (repository or "").strip().strip("/")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise UpdateError("Informe o repositório no formato usuario/nome-do-repositorio.")
    return repository


def _request(url: str, timeout: int = 25):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    try:
        response = urllib.request.urlopen(req, timeout=timeout)
        final_host = (urllib.parse.urlparse(response.geturl()).hostname or "").lower()
        original_host = (urllib.parse.urlparse(url).hostname or "").lower()
        # API requests stay on api.github.com; release files may redirect to GitHub asset hosts.
        allowed = {"api.github.com"} if original_host == "api.github.com" else ALLOWED_DOWNLOAD_HOSTS
        if final_host not in allowed:
            response.close()
            raise UpdateError("O servidor de download redirecionou para um domínio não autorizado.")
        return response
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise UpdateError("Não encontrei uma Release pública nesse repositório.") from exc
        if exc.code == 403:
            raise UpdateError("O GitHub limitou temporariamente as consultas. Tente novamente mais tarde.") from exc
        raise UpdateError(f"O GitHub respondeu com erro HTTP {exc.code}.") from exc
    except urllib.error.URLError as exc:
        raise UpdateError(f"Não foi possível conectar ao GitHub: {exc.reason}") from exc


def check_latest(repository: str, current_version: str = APP_VERSION) -> dict:
    repository = _repo_name(repository)
    url = f"https://api.github.com/repos/{repository}/releases/latest"
    with _request(url) as response:
        try:
            release = json.loads(response.read(2_000_000).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise UpdateError("A resposta do GitHub não contém uma Release válida.") from exc

    tag = str(release.get("tag_name") or "")
    remote_version = _version_tuple(tag)
    current = _version_tuple(current_version)
    assets = release.get("assets") or []
    installer = next(
        (asset for asset in assets if re.fullmatch(r"ZN_Optimizer_Setup_[0-9][0-9A-Za-z_.-]*\.exe", str(asset.get("name", "")), re.I)),
        None,
    )
    checksum = next(
        (asset for asset in assets if str(asset.get("name", "")).lower() == "sha256sums.txt"),
        None,
    )

    result = {
        "repository": repository,
        "current_version": current_version,
        "latest_version": tag.lstrip("vV"),
        "is_update": remote_version > current,
        "release_name": str(release.get("name") or tag),
        "notes": str(release.get("body") or "Sem notas de versão.")[:12000],
        "release_url": str(release.get("html_url") or f"https://github.com/{repository}/releases/latest"),
        "installer_name": str(installer.get("name")) if installer else None,
        "installer_url": str(installer.get("browser_download_url")) if installer else None,
        "checksum_name": str(checksum.get("name")) if checksum else None,
        "checksum_url": str(checksum.get("browser_download_url")) if checksum else None,
    }
    if result["is_update"] and (not installer or not checksum):
        result["installable"] = False
        result["warning"] = "A Release precisa incluir o instalador e SHA256SUMS.txt para permitir atualização segura."
    else:
        result["installable"] = bool(result["is_update"])
        result["warning"] = ""
    return result


def _download_bytes(url: str, max_bytes: int) -> bytes:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or (parsed.hostname or "").lower() not in ALLOWED_DOWNLOAD_HOSTS:
        raise UpdateError("URL de download não autorizada. Use assets de uma Release do GitHub.")
    with _request(url, timeout=60) as response:
        chunks = []
        total = 0
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise UpdateError("O arquivo excede o limite de download permitido.")
            chunks.append(chunk)
        return b"".join(chunks)


def download_verified_installer(update: dict, destination_dir: str) -> str:
    if not update.get("is_update") or not update.get("installable"):
        raise UpdateError("Não há uma atualização instalável disponível.")
    filename = os.path.basename(str(update.get("installer_name") or ""))
    if not re.fullmatch(r"ZN_Optimizer_Setup_[0-9][0-9A-Za-z_.-]*\.exe", filename, re.I):
        raise UpdateError("Nome do instalador inesperado.")

    checksum_text = _download_bytes(str(update.get("checksum_url") or ""), 1_000_000).decode("utf-8", "replace")
    expected = None
    for line in checksum_text.splitlines():
        match = re.match(r"^\s*([a-fA-F0-9]{64})\s+\*?(.+?)\s*$", line)
        if match and os.path.basename(match.group(2)) == filename:
            expected = match.group(1).lower()
            break
    if not expected:
        raise UpdateError(f"Não encontrei o SHA-256 de {filename} em SHA256SUMS.txt.")

    payload = _download_bytes(str(update.get("installer_url") or ""), 512 * 1024 * 1024)
    actual = hashlib.sha256(payload).hexdigest()
    if actual != expected:
        raise UpdateError("A verificação SHA-256 falhou. O instalador foi descartado por segurança.")

    target_dir = Path(destination_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / filename
    temp = target.with_suffix(target.suffix + ".part")
    temp.write_bytes(payload)
    os.replace(temp, target)
    return str(target)


def _powershell_literal(value: str) -> str:
    """Escapa um valor como literal seguro entre aspas simples do PowerShell."""
    return "'" + str(value).replace("'", "''") + "'"


def launch_installer_after_exit(installer_path: str, parent_pid: int | None = None) -> None:
    """Agenda o setup, solicita elevação UAC e reinicia o ZN mesmo se houver falha."""
    if sys.platform != "win32":
        raise UpdateError("A instalação automática só está disponível no Windows.")
    if not getattr(sys, "frozen", False):
        raise UpdateError("Execute a versão instalada do ZN para atualizar automaticamente.")

    installer = Path(installer_path).resolve()
    if not installer.is_file():
        raise UpdateError("O instalador baixado não foi encontrado.")

    app_exe = Path(sys.executable).resolve()
    pid = int(parent_pid or os.getpid())
    script = installer.parent / "zn_apply_update.ps1"
    log_file = installer.parent / "zn_update.log"

    # O script espera o ZN fechar, eleva SOMENTE o Setup via UAC, instala,
    # reinicia o app sem herdar a pasta _MEI antiga e registra cada etapa.
    content = f"""$ErrorActionPreference = 'Stop'
$parentPid = {pid}
$appPath = {_powershell_literal(str(app_exe))}
$installerPath = {_powershell_literal(str(installer))}
$logPath = {_powershell_literal(str(log_file))}

function Write-UpdateLog([string]$message) {{
    try {{
        $line = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  $message"
        Add-Content -LiteralPath $logPath -Value $line -Encoding UTF8
    }} catch {{ }}
}}

function Restart-ZN {{
    if (Test-Path -LiteralPath $appPath) {{
        $env:PYINSTALLER_RESET_ENVIRONMENT = '1'
        Start-Process -FilePath $appPath -WorkingDirectory (Split-Path -Parent $appPath)
        Write-UpdateLog "Aplicativo reaberto: $appPath"
    }} else {{
        Write-UpdateLog "ERRO: executável do ZN não encontrado para reabrir: $appPath"
    }}
}}

Write-UpdateLog "Atualização iniciada. Instalador: $installerPath"
try {{
    $deadline = (Get-Date).AddMinutes(3)
    while (Get-Process -Id $parentPid -ErrorAction SilentlyContinue) {{
        if ((Get-Date) -gt $deadline) {{
            throw "O ZN Optimizer não fechou dentro do tempo esperado."
        }}
        Start-Sleep -Milliseconds 400
    }}
    Write-UpdateLog "Processo antigo fechado."

    # O Inno Setup exige administrador. -Verb RunAs solicita confirmação UAC
    # ao usuário antes de substituir os arquivos em Program Files.
    $setup = Start-Process -FilePath $installerPath -ArgumentList @(
        '/VERYSILENT',
        '/SUPPRESSMSGBOXES',
        '/NORESTART',
        '/CLOSEAPPLICATIONS'
    ) -Verb RunAs -Wait -PassThru

    Write-UpdateLog "Instalador finalizado com código: $($setup.ExitCode)"
    if ($setup.ExitCode -ne 0) {{
        throw "O instalador terminou com código $($setup.ExitCode)."
    }}

    Restart-ZN
    Write-UpdateLog "Atualização concluída com sucesso."
    exit 0
}} catch {{
    $message = $_.Exception.Message
    Write-UpdateLog "FALHA: $message"

    # Se o UAC for cancelado ou o Setup falhar, abre novamente a versão anterior.
    try {{
        Restart-ZN
    }} catch {{
        Write-UpdateLog "Falha ao reabrir o ZN: $($_.Exception.Message)"
    }}

    try {{
        Add-Type -AssemblyName System.Windows.Forms
        $body = "A atualização não foi concluída." + [Environment]::NewLine + [Environment]::NewLine +
            $message + [Environment]::NewLine + [Environment]::NewLine +
            "O ZN tentou reabrir a versão anterior." + [Environment]::NewLine + "Log: $logPath"
        [System.Windows.Forms.MessageBox]::Show(
            $body,
            "ZN Optimizer - Atualização",
            [System.Windows.Forms.MessageBoxButtons]::OK,
            [System.Windows.Forms.MessageBoxIcon]::Warning
        ) | Out-Null
    }} catch {{
        Write-UpdateLog "Não foi possível mostrar a mensagem de erro."
    }}
    exit 1
}}
"""
    script.write_text(content, encoding="utf-8-sig")
    flags = (
        getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
        | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
    )
    subprocess.Popen(
        [
            "powershell.exe",
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-WindowStyle",
            "Hidden",
            "-File",
            str(script),
        ],
        cwd=str(script.parent),
        creationflags=flags,
        close_fds=True,
    )
