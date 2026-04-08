from __future__ import annotations

import os
import sys
from pathlib import Path


def get_runtime_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def get_data_file_path(base_dir: Path | None = None) -> Path:
    runtime_base = base_dir or get_runtime_base_dir()
    return runtime_base / "data" / "pagos_data.json"


def get_legacy_candidate_paths(base_dir: Path | None = None) -> list[Path]:
    runtime_base = base_dir or get_runtime_base_dir()
    roaming_dir = Path(os.getenv("APPDATA", "")) if os.getenv("APPDATA") else None

    candidates = [
        runtime_base / "pagos_data.json",
        runtime_base / "database.db",
        runtime_base / "data" / "database.db",
        runtime_base / "data" / "pagos_data.json",
        runtime_base / "pagos_data_legacy.json",
    ]

    if roaming_dir is not None:
        candidates.extend(
            [
                roaming_dir / "GestorDePagos" / "pagos_data.json",
                roaming_dir / "GestorDePagos" / "database.db",
            ]
        )

    # Elimina duplicados manteniendo orden.
    unique: list[Path] = []
    seen: set[str] = set()
    for path in candidates:
        key = str(path).lower()
        if key in seen:
            continue
        seen.add(key)
        unique.append(path)
    return unique

