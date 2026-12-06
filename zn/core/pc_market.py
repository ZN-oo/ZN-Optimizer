"""PC Market: live price lookup using Google Shopping results via SerpApi.

The API key is stored locally with Windows DPAPI and never written in clear text.
"""
from __future__ import annotations

import base64
import ctypes
import json
import os
import re
import sys
import time
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen


SERPAPI_ENDPOINT = "https://serpapi.com/search"
SERPAPI_SIGNUP_URL = "https://serpapi.com/"
MAX_RESULTS = 40
USER_AGENT = "ZN-Optimizer-PC-Market/1.0"


class MarketError(RuntimeError):
    """Safe, user-facing error from the online price provider."""


def _dpapi_transform(payload: bytes, protect: bool) -> bytes:
    """Use Windows Data Protection API; data is tied to the current Windows user."""
    if sys.platform != "win32":
        raise RuntimeError("A proteção DPAPI só está disponível no Windows.")

    from ctypes import wintypes

    class DATA_BLOB(ctypes.Structure):
        _fields_ = [
            ("cbData", wintypes.DWORD),
            ("pbData", ctypes.POINTER(ctypes.c_ubyte)),
        ]

    source_buffer = ctypes.create_string_buffer(payload)
    source = DATA_BLOB(
        len(payload),
        ctypes.cast(source_buffer, ctypes.POINTER(ctypes.c_ubyte)),
    )
    destination = DATA_BLOB()
    crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    if protect:
        function = crypt32.CryptProtectData
        function.argtypes = [
            ctypes.POINTER(DATA_BLOB), wintypes.LPCWSTR, ctypes.c_void_p,
            ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD,
            ctypes.POINTER(DATA_BLOB),
        ]
        function.restype = wintypes.BOOL
        ok = function(
            ctypes.byref(source), "ZN PC Market API key", None,
            None, None, 0x1, ctypes.byref(destination),
        )
    else:
        description = wintypes.LPWSTR()
        function = crypt32.CryptUnprotectData
        function.argtypes = [
            ctypes.POINTER(DATA_BLOB), ctypes.POINTER(wintypes.LPWSTR),
            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
            wintypes.DWORD, ctypes.POINTER(DATA_BLOB),
        ]
        function.restype = wintypes.BOOL
        ok = function(
            ctypes.byref(source), ctypes.byref(description), None,
            None, None, 0x1, ctypes.byref(destination),
        )
        if description:
            kernel32.LocalFree.argtypes = [ctypes.c_void_p]
            kernel32.LocalFree.restype = ctypes.c_void_p
            kernel32.LocalFree(ctypes.cast(description, ctypes.c_void_p))

    if not ok:
        error = ctypes.get_last_error()
        raise OSError(error, "O Windows não conseguiu proteger/abrir a chave de API.")

    try:
        return ctypes.string_at(destination.pbData, destination.cbData)
    finally:
        kernel32.LocalFree.argtypes = [ctypes.c_void_p]
        kernel32.LocalFree.restype = ctypes.c_void_p
        kernel32.LocalFree(ctypes.cast(destination.pbData, ctypes.c_void_p))


def store_api_key(path: str | os.PathLike[str], api_key: str) -> None:
    """Encrypt and save a SerpApi key with the current Windows user's DPAPI."""
    key = (api_key or "").strip()
    if not key:
        raise ValueError("Informe uma chave de API.")
    protected = _dpapi_transform(key.encode("utf-8"), protect=True)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".tmp")
    temporary.write_bytes(protected)
    os.replace(temporary, target)


def load_api_key(path: str | os.PathLike[str]) -> str:
    """Read the current user's encrypted API key; SERPAPI_KEY is an optional dev override."""
    env_key = os.environ.get("SERPAPI_KEY", "").strip()
    if env_key:
        return env_key
    target = Path(path)
    if not target.is_file():
        return ""
    try:
        encrypted = target.read_bytes()
        if not encrypted:
            return ""
        return _dpapi_transform(encrypted, protect=False).decode("utf-8").strip()
    except Exception:
        return ""


def clear_api_key(path: str | os.PathLike[str]) -> None:
    target = Path(path)
    try:
        target.unlink(missing_ok=True)
    except OSError as exc:
        raise MarketError("Não foi possível remover a chave salva neste Windows.") from exc


def is_price_query(question: str) -> bool:
    """Conservative intent detection for queries that explicitly ask about current prices."""
    q = (question or "").casefold()
    triggers = (
        "preço", "preco", "preços", "precos", "quanto custa", "quanto está",
        "quanto esta", "mais barato", "mais barata", "mais caro", "mais cara",
        "onde comprar", "onde acho", "comparar preço", "comparar preco",
        "comparar preços", "comparar precos", "pesquisar preço", "pesquisar preco",
        "menor preço", "menor preco", "maior preço", "maior preco",
    )
    return any(term in q for term in triggers)


def product_query_from_question(question: str) -> str:
    """Remove question wording while keeping the exact component/model tokens."""
    q = re.sub(r"\s+", " ", (question or "")).strip()
    prefixes = (
        r"^(?:por favor[, ]*)?(?:qual|quais)\s+(?:é|e|são|sao)\s+",
        r"^quanto\s+(?:custa|está|esta)\s+",
        r"^(?:onde\s+(?:comprar|acho|encontro)\s+)",
        r"^(?:pesquise|pesquisar|pesquisa|procure|procurar|compare|comparar)\s+(?:o\s+)?(?:preço|preco|preços|precos)\s+(?:de\s+)?",
        r"^(?:qual\s+(?:é|e)\s+)?(?:o\s+)?(?:mais\s+barato|mais\s+barata|menor\s+preço|menor\s+preco)\s+(?:de\s+)?",
    )
    for pattern in prefixes:
        q = re.sub(pattern, "", q, flags=re.IGNORECASE).strip()

    q = re.sub(r"^(?:pesquise|pesquisar|pesquisa|procure|procurar|compare|comparar)\s+", "", q, flags=re.IGNORECASE)
    noise = (
        r"\b(?:menor|maior|mais\s+barato|mais\s+barata|mais\s+caro|mais\s+cara)\b",
        r"\b(?:preço|preco|preços|precos|valor|valores|oferta|ofertas)\b",
        r"\b(?:encontrado|encontrada|encontrados|encontradas|hoje|atualmente|agora|no\s+brasil|no\s+mercado)\b",
        r"\b(?:onde\s+comprar|onde\s+acho|onde\s+encontro)\b",
        r"\b(?:e|de|do|da|dos|das|para|o|a|um|uma)\b",
    )
    for pattern in noise:
        q = re.sub(pattern, " ", q, flags=re.IGNORECASE)
    q = re.sub(r"\s+", " ", q).strip(" ?!.,;:")
    return q or (question or "").strip()



_PC_TERMS = (
    "pc", "computador", "computadores", "notebook", "laptop", "processador", "cpu",
    "core i3", "core i5", "core i7", "core i9", "ryzen", "xeon", "gpu", "rtx",
    "gtx", "radeon", "placa de video", "placa mae", "motherboard", "b450", "b550",
    "am4", "am5", "lga", "ddr3", "ddr4", "ddr5", "memoria ram", "ram",
    "ssd", "nvme", "m2", "sata", "hd interno", "fonte atx", "fonte de pc",
    "gabinete", "cooler", "water cooler", "ventoinha", "fan de pc",
    "monitor", "teclado", "mouse", "headset", "webcam", "placa de rede",
    "placa wifi", "roteador wifi", "adaptador bluetooth", "placa mae",
)


def is_pc_product_query(query: str) -> bool:
    """Permit price searches only for computer components and PC peripherals."""
    normalized = unicodedata.normalize("NFKD", (query or "").casefold())
    normalized = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    normalized = re.sub(r"[^a-z0-9]+", " ", normalized).strip()
    return any(
        re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", normalized)
        for term in _PC_TERMS
    )

def _valid_https_url(value: Any) -> str:
    url = str(value or "").strip()
    parsed = urlsplit(url)
    if parsed.scheme.lower() != "https" or not parsed.netloc:
        return ""
    return url


def _extract_price(item: dict[str, Any]) -> float | None:
    raw_price = str(item.get("price") or "").strip().upper()
    # O gl=br deve retornar valores locais; não misture USD/EUR com BRL.
    if raw_price and ("US$" in raw_price or "€" in raw_price or "£" in raw_price):
        return None
    if "$" in raw_price and "R$" not in raw_price:
        return None
    value = item.get("extracted_price")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        price = float(value)
        return price if price > 0 else None

    raw = str(item.get("price") or "").strip()
    # Google Shopping BR generally returns a string such as "R$ 1.299,90".
    digits = re.sub(r"[^\d,.-]", "", raw)
    if not digits:
        return None
    if "," in digits and "." in digits:
        digits = digits.replace(".", "").replace(",", ".")
    elif "," in digits:
        digits = digits.replace(",", ".")
    try:
        price = float(digits)
    except ValueError:
        return None
    return price if price > 0 else None


def _format_price(price: float) -> str:
    value = f"{price:,.2f}"
    value = value.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {value}"


def normalize_results(payload: dict[str, Any], query: str, limit: int = MAX_RESULTS) -> dict[str, Any]:
    raw_results = payload.get("shopping_results") or []
    if not isinstance(raw_results, list):
        raw_results = []

    results: list[dict[str, Any]] = []
    seen: set[tuple[str, str, float]] = set()
    for row in raw_results[:MAX_RESULTS]:
        if not isinstance(row, dict):
            continue
        price = _extract_price(row)
        link = _valid_https_url(row.get("product_link") or row.get("link"))
        title = str(row.get("title") or "").strip()
        store = str(row.get("source") or row.get("merchant") or "").strip()
        if price is None or not title or not store or not link:
            continue
        condition = str(row.get("second_hand_condition") or "").strip()
        identity = (title.casefold(), store.casefold(), price)
        if identity in seen:
            continue
        seen.add(identity)
        results.append({
            "title": title[:240],
            "store": store[:120],
            "price": price,
            "price_text": _format_price(price),
            "link": link,
            "delivery": str(row.get("delivery") or "Frete não informado")[:180],
            "condition": condition[:80] or "Condição não informada",
            "rating": row.get("rating"),
            "reviews": row.get("reviews"),
            "thumbnail": _valid_https_url(row.get("thumbnail")),
            "position": row.get("position"),
        })

    results.sort(key=lambda x: x["price"])
    results = results[:max(1, min(int(limit), MAX_RESULTS))]
    fetched_at = datetime.now().astimezone().isoformat(timespec="seconds")
    return {
        "query": query,
        "fetched_at": fetched_at,
        "count": len(results),
        "results": results,
        "cheapest": results[0] if results else None,
        "most_expensive": results[-1] if results else None,
        "search_url": str((payload.get("search_metadata") or {}).get("google_url") or ""),
    }


def search_google_shopping(
    query: str,
    api_key: str,
    timeout: int = 25,
    limit: int = MAX_RESULTS,
) -> dict[str, Any]:
    """Search Google Shopping in Brazil and normalize store offers returned by SerpApi."""
    q = (query or "").strip()
    key = (api_key or "").strip()
    if not q:
        raise ValueError("Digite o nome completo da peça ou produto que deseja pesquisar.")
    if not is_pc_product_query(q):
        raise MarketError("O comparador desta página pesquisa apenas peças e periféricos de computador.")
    if not key:
        raise MarketError("Falta configurar a chave SerpApi. A pesquisa de preços online está desativada.")

    params = {
        "engine": "google_shopping",
        "q": q,
        "google_domain": "google.com.br",
        "gl": "br",
        "hl": "pt-br",
        "api_key": key,
    }
    url = SERPAPI_ENDPOINT + "?" + urlencode(params)
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if exc.code in (401, 403):
            raise MarketError("A chave do serviço de pesquisa foi recusada. Confira a chave e a conta SerpApi.") from None
        if exc.code == 429:
            raise MarketError("O limite de pesquisas da sua conta foi atingido. Tente novamente no próximo período.") from None
        raise MarketError(f"O serviço de preços respondeu com erro HTTP {exc.code}.") from None
    except URLError:
        raise MarketError("Não foi possível conectar ao serviço de preços. Verifique sua internet.") from None
    except (TimeoutError, OSError):
        raise MarketError("A consulta de preços demorou demais ou não pôde ser concluída.") from None
    except json.JSONDecodeError:
        raise MarketError("O serviço de preços devolveu uma resposta que não pôde ser lida.") from None

    if not isinstance(payload, dict):
        raise MarketError("O serviço de preços devolveu um formato inesperado.")
    if payload.get("error"):
        error_text = str(payload.get("error", "")).lower()
        if "invalid api key" in error_text or "api key" in error_text:
            raise MarketError("A chave do serviço de pesquisa foi recusada. Confira a chave e a conta SerpApi.")
        raise MarketError("O serviço de preços não conseguiu concluir a consulta. Tente novamente mais tarde.")

    result = normalize_results(payload, q, limit)
    if not result["results"]:
        result["message"] = "Nenhuma oferta com preço e link verificáveis foi retornada para essa pesquisa."
    return result


def format_price_comparison(result: dict[str, Any]) -> str:
    """Create a concise summary using only real normalized results."""
    results = result.get("results") or []
    if not results:
        return "Não encontrei ofertas com preço verificável nesta consulta. Tente informar o modelo completo da peça."
    cheapest = result["cheapest"]
    highest = result["most_expensive"]
    lines = [
        f"Pesquisa: {result.get('query', '')}",
        f"Ofertas encontradas: {len(results)}",
        f"Consulta realizada em: {result.get('fetched_at', 'horário não disponível')}",
        f"Menor preço encontrado: {cheapest['price_text']} — {cheapest['store']}",
        f"Maior preço encontrado: {highest['price_text']} — {highest['store']}",
        "",
        "Compare o modelo exato, condição do produto, vendedor, frete, prazo e garantia antes de decidir.",
        "Os valores são os anúncios retornados nesta consulta, não uma garantia de que todas as lojas foram pesquisadas.",
    ]
    return "\n".join(lines)
