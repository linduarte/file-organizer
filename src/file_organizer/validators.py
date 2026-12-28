"""Validações e normalizações de caminhos e extensões de arquivos."""
from pathlib import Path


def validate_folder(folder_path: str) -> Path:
    """Valida se o caminho informado existe e é um diretório."""
    folder = Path(folder_path).expanduser().resolve()

    if not folder.exists():
        raise ValueError(f"A pasta especificada não existe: {folder}")
    if not folder.is_dir():
        raise ValueError(f"O caminho informado não é um diretório: {folder}")

    return folder


def normalize_extension(file_type: str | None) -> str | None:
    """Normaliza a extensão (ex.: '.PDF' -> 'pdf')."""
    if not file_type:
        return None

    normalized = file_type.strip().lower().lstrip(".")
    if not normalized or "/" in normalized or "\\" in normalized:
        raise ValueError(f"Extensão inválida: {file_type}")

    return normalized