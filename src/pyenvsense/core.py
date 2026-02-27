from __future__ import annotations

import socket
import ssl
import sys
import urllib.request
import urllib.error
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

from .providers import detect_provider, ProviderHint


# ----------------------------
# SSL FIX (CRITICAL)
# ----------------------------
def _make_ssl_context() -> ssl.SSLContext:
    """
    Prefer OS trust store (fixes CERTIFICATE_VERIFY_FAILED on macOS).
    """
    try:
        import truststore  # type: ignore

        ctx = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.check_hostname = True
        ctx.verify_mode = ssl.CERT_REQUIRED
        return ctx
    except Exception:
        return ssl.create_default_context()


# ----------------------------
# ERRORS
# ----------------------------
class DownloadError(RuntimeError):
    """Raised when smart_download fails with helpful context."""


# ----------------------------
# DATA STRUCTURE
# ----------------------------
@dataclass(frozen=True)
class EnvReport:
    python: str
    platform: str
    is_notebook: bool
    provider: Optional[str]
    internet_ok: bool
    internet_reason: str


# ----------------------------
# ENV DETECTION
# ----------------------------
def _is_notebook() -> bool:
    try:
        from IPython import get_ipython  # type: ignore

        ip = get_ipython()
        if not ip:
            return False
        return "IPKernelApp" in ip.config
    except Exception:
        return False


def _internet_probe(timeout_s: float = 2.0) -> Tuple[bool, str]:
    try:
        socket.setdefaulttimeout(timeout_s)
        with socket.create_connection(("1.1.1.1", 443), timeout=timeout_s):
            return True, "Outbound TCP/TLS looks available."
    except Exception as e:
        return False, f"Network probe failed: {e}"


def diagnose() -> EnvReport:
    internet_ok, reason = _internet_probe()

    return EnvReport(
        python=sys.version.split()[0],
        platform=sys.platform,
        is_notebook=_is_notebook(),
        provider=detect_provider().name if detect_provider() else None,
        internet_ok=internet_ok,
        internet_reason=reason,
    )


# ----------------------------
# DOWNLOAD CORE
# ----------------------------
def _download_via_urllib(url: str, dest: Path, timeout_s: float = 20.0) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)

    req = urllib.request.Request(
        url,
        headers={"User-Agent": "pyenvsense/0.1"},
    )

    ctx = _make_ssl_context()

    with urllib.request.urlopen(req, timeout=timeout_s, context=ctx) as resp:
        data = resp.read()
        dest.write_bytes(data)


# ----------------------------
# ERROR FORMATTER
# ----------------------------
def _format_http_error_message(
    report: EnvReport,
    prov: Optional[ProviderHint],
    url: str,
    dest: str,
    err: str,
) -> str:
    lines = []
    lines.append("❌ Download failed.\n")
    lines.append(f"URL: {url}")
    lines.append(f"Destination: {dest}")
    lines.append(f"Error: {err}\n")

    lines.append("Environment:")
    lines.append(f"- Python: {report.python}")
    lines.append(f"- Platform: {report.platform}")
    lines.append(f"- Notebook: {report.is_notebook}")
    lines.append(f"- Provider: {report.provider or 'unknown'}\n")

    lines.append("Next steps:")

    if "CERTIFICATE_VERIFY_FAILED" in err:
        lines.append("1) SSL verification failed.")
        lines.append("2) Ensure truststore is installed: pip install truststore")
        lines.append("3) Retry the download.")

    elif "403" in err or "401" in err:
        lines.append("1) Access denied (auth required).")

    elif "404" in err:
        lines.append("1) URL not found.")

    else:
        if prov:
            lines.append(f"1) {prov.upload_instructions}")
        lines.append("2) Try a different URL or download manually.")

    return "\n".join(lines)


# ----------------------------
# PUBLIC API
# ----------------------------
def smart_download(
    url: str,
    dest: str,
    overwrite: bool = False,
    timeout_s: float = 20.0,
) -> Path:
    path = Path(dest)

    if path.exists() and not overwrite:
        return path

    report = diagnose()
    prov = detect_provider()

    try:
        _download_via_urllib(url, path, timeout_s)
        return path

    except urllib.error.URLError as e:
        raise DownloadError(
            _format_http_error_message(
                report, prov, url, dest, f"URLError: {e.reason}"
            )
        ) from e

    except Exception as e:
        raise DownloadError(
            _format_http_error_message(report, prov, url, dest, str(e))
        ) from e
