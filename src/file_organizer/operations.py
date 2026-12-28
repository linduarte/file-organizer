"""Organizador de arquivos por extensão."""
import logging
import shutil
from dataclasses import dataclass
from pathlib import Path

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()


@dataclass
class OrganizeResult:
    """Resumo dos resultados da organização de arquivos."""

    discovered: int = 0
    moved: int = 0
    skipped: int = 0
    errors: int = 0


def setup_logging(log_file: Path) -> None:
    """Configura o registro em arquivo de log."""
    logging.basicConfig(
        filename=str(log_file),
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        encoding="utf-8",
    )


def resolve_collision(destination: Path) -> Path:
    """Evita sobrescrever arquivos com o mesmo nome adicionando sufixo numérico."""
    if not destination.exists():
        return destination

    stem = destination.stem
    suffix = destination.suffix
    parent = destination.parent
    counter = 1

    while True:
        candidate = parent / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def organize_files(
    folder: Path,
    file_type: str | None = None,
    dry_run: bool = False,
) -> OrganizeResult:
    """Escaneia a pasta raiz e move arquivos para subpastas por extensão."""
    result = OrganizeResult()
    files = [
        item for item in folder.iterdir() if item.is_file() and not item.is_symlink()
    ]

    if file_type:
        files = [f for f in files if f.suffix.lower().lstrip(".") == file_type]

    result.discovered = len(files)
    if result.discovered == 0:
        console.print("[yellow]Nenhum arquivo encontrado para organizar.[/yellow]")
        logging.info("Nenhum arquivo encontrado em %s (filtro=%s)", folder, file_type)
        return result

    logging.info(
        "Iniciando organização em %s | filtro=%s | dry_run=%s | arquivos=%d",
        folder,
        file_type or "todos",
        dry_run,
        result.discovered,
    )

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Processando arquivos...", total=result.discovered)

        for file in files:
            extension = file.suffix.lower().lstrip(".")
            if not extension:
                result.skipped += 1
                logging.warning("Ignorado (sem extensão): %s", file.name)
                progress.advance(task)
                continue

            target_dir = folder / extension
            target_path = resolve_collision(target_dir / file.name)

            if dry_run:
                console.print(
                    f"[cyan][DRY-RUN][/cyan] {file.name} -> {extension}/{target_path.name}"
                )
                result.moved += 1
                progress.advance(task)
                continue

            try:
                target_dir.mkdir(exist_ok=True)
                shutil.move(str(file), str(target_path))
                logging.info("Movido: %s -> %s", file, target_path)
                result.moved += 1
            except (PermissionError, OSError) as exc:
                result.errors += 1
                logging.error("Erro ao mover %s: %s", file, exc)
                console.print(f"[red]Erro ao mover {file.name}:[/red] {exc}")

            progress.advance(task)

    return result
