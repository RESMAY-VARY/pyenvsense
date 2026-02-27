from __future__ import annotations

import argparse
from .core import diagnose


def format_report(r):
    lines = []
    lines.append("🔍 PyEnvSense Diagnostic Report\n")
    lines.append(f"Python Version : {r.python}")
    lines.append(f"Platform       : {r.platform}")
    lines.append(f"Notebook       : {r.is_notebook}")
    lines.append(f"Provider       : {r.provider or 'unknown'}")
    lines.append("")
    lines.append("🌐 Network Status:")
    status = "OK ✅" if r.internet_ok else "BLOCKED ❌"
    lines.append(f"  Internet     : {status}")
    lines.append(f"  Details      : {r.internet_reason}")
    lines.append("")

    if not r.internet_ok:
        lines.append("⚠️ Issue Detected:")
        lines.append("Your environment is blocking outbound network access.\n")
        lines.append("💡 What you can do:")
        lines.append("1. Upload files manually (drag & drop or notebook UI)")
        lines.append("2. Run code locally (no restrictions)")
        lines.append("3. Ask admin/instructor to enable internet or provide datasets")
    else:
        lines.append("✅ No major network restrictions detected.")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(prog="pyenvsense", description="Diagnose Python environment restrictions")
    parser.add_argument("command", choices=["doctor"], help="Run environment diagnostics")
    args = parser.parse_args()

    if args.command == "doctor":
        print(format_report(diagnose()))


if __name__ == "__main__":
    main()
