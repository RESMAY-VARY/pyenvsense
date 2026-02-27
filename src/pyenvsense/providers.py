from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ProviderHint:
    name: str
    upload_instructions: str


def detect_provider() -> Optional[ProviderHint]:
    """
    Return platform hints when we recognize a hosted environment.
    Keep this conservative; false positives are worse than misses.
    """
    env = os.environ

    # Kaggle
    if env.get("KAGGLE_KERNEL_RUN_TYPE") or env.get("KAGGLE_URL_BASE"):
        return ProviderHint(
            name="kaggle",
            upload_instructions=(
                "Kaggle detected. Use the 'Add data' button (right panel) or "
                "upload via the Kaggle dataset interface. You can also attach files via the notebook UI."
            ),
        )

    # Google Colab
    if "google.colab" in sys.modules or env.get("COLAB_GPU") is not None:
        return ProviderHint(
            name="colab",
            upload_instructions=(
                "Colab detected. Use the left Files pane → Upload, or mount Google Drive:\n"
                "from google.colab import drive; drive.mount('/content/drive')"
            ),
        )

    # Jupyter (generic)
    if env.get("JUPYTERHUB_USER") or env.get("JPY_PARENT_PID"):
        return ProviderHint(
            name="jupyter",
            upload_instructions=(
                "Jupyter detected. If downloads are blocked, upload files via the Jupyter file browser "
                "or ask your admin to allow outbound HTTP/DNS."
            ),
        )

    return None
