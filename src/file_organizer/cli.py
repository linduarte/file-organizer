"""Interface de linha de comando para o organizador de arquivos."""

import argparse
from pathlib import Path

from rich.console import Console
from rich.table import Table

from file_organizer.operations import organize_files, setup_logging
from file_organizer.validators import normalize_extension, validate_folder

console = Console()


def build_parser() -> argparse.ArgumentParser:
    """Create and configure the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="organizer",
        description="Organize arquivos de uma pasta em subpastas por extensão.",
    )
    parser.add_argument(
        "--folder",
        required=True,
        help="Pasta contendo os arquivos a serem organizados.",
    )
    parser.add_argument(
        "--type",
        dest="file_type",
        default=None,
        help="Extensão específica para filtrar (ex.: pdf, jpg).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Exibe o que seria movido sem alterar nenhum arquivo.",
    )
    parser.add_argument(
        "--log",
        default="organizer.log",
        help="Caminho do arquivo de log (padrão: organizer.log).",
    )
    return parser


def print_summary(
    discovered: int, moved: int, skipped: int, errors: int, dry_run: bool
) -> None:
    """Exibe o resumo da operação de organização em uma tabela."""
    title = "Resumo (Prévia)" if dry_run else "Resumo da Organização"
    table = Table(title=title)
    table.add_column("Métrica", style="bold")
    table.add_column("Quantidade", justify="right")

    table.add_row("Encontrados", str(discovered))
    table.add_row("Movidos" if not dry_run else "Seriam movidos", str(moved))
    table.add_row("Ignorados", str(skipped))
    table.add_row("Erros", str(errors))

    console.print(table)


def main() -> None:
    """Executa a interface de linha de comando do organizador."""
    parser = build_parser()
    args = parser.parse_args()

    try:
        folder = validate_folder(args.folder)
        file_type = normalize_extension(args.file_type)
    except ValueError as exc:
        parser.error(str(exc))

    setup_logging(Path(args.log).expanduser().resolve())
    result = organize_files(folder=folder, file_type=file_type, dry_run=args.dry_run)
    print_summary(
        discovered=result.discovered,
        moved=result.moved,
        skipped=result.skipped,
        errors=result.errors,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
