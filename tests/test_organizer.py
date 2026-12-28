"""Test suite for the file organizer operations and validators."""

from pathlib import Path

import pytest

from file_organizer.operations import organize_files
from file_organizer.validators import normalize_extension, validate_folder


def test_validate_folder_valid(tmp_path: Path) -> None:
    """Verify that a valid folder path is resolved."""
    resolved = validate_folder(str(tmp_path))
    assert resolved == tmp_path.resolve()


def test_validate_folder_missing_raises(tmp_path: Path) -> None:
    """Verify that a missing folder path raises an error."""
    missing = tmp_path / "nao_existe"
    with pytest.raises(ValueError, match="não existe"):
        validate_folder(str(missing))


def test_validate_folder_file_raises(tmp_path: Path) -> None:
    """Verify that a file path raises an error when a folder is required."""
    arquivo = tmp_path / "arquivo.txt"
    arquivo.write_text("conteudo", encoding="utf-8")
    with pytest.raises(ValueError, match="não é um diretório"):
        validate_folder(str(arquivo))


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("pdf", "pdf"),
        (".PDF", "pdf"),
        ("  JpG ", "jpg"),
        (None, None),
    ],
)
def test_normalize_extension_valid(raw: str | None, expected: str | None) -> None:
    """Verify that extension values are normalized as expected."""
    assert normalize_extension(raw) == expected


@pytest.mark.parametrize("raw", ["../etc", "a\\b", "."])
def test_normalize_extension_invalid(raw: str) -> None:
    """Verify that invalid extension values raise an error."""
    with pytest.raises(ValueError, match="Extensão inválida"):
        normalize_extension(raw)


def test_organize_files_dry_run_does_not_move(tmp_path: Path) -> None:
    """Verify that a dry run discovers files without moving them."""
    pdf = tmp_path / "doc.pdf"
    txt = tmp_path / "notas.txt"
    pdf.write_text("pdf", encoding="utf-8")
    txt.write_text("txt", encoding="utf-8")

    result = organize_files(folder=tmp_path, dry_run=True)

    assert result.discovered == 2
    assert result.moved == 2
    assert result.skipped == 0
    assert result.errors == 0
    assert pdf.exists()
    assert txt.exists()
    assert not (tmp_path / "pdf").exists()
    assert not (tmp_path / "txt").exists()


def test_organize_files_filter_by_type_and_move(tmp_path: Path) -> None:
    """Verify that filtering by type moves only matching files."""
    pdf = tmp_path / "doc.pdf"
    txt = tmp_path / "notas.txt"
    pdf.write_text("pdf", encoding="utf-8")
    txt.write_text("txt", encoding="utf-8")

    result = organize_files(folder=tmp_path, file_type="pdf", dry_run=False)

    assert result.discovered == 1
    assert result.moved == 1
    assert not pdf.exists()
    assert (tmp_path / "pdf" / "doc.pdf").exists()
    assert txt.exists()


def test_organize_files_resolves_name_collision(tmp_path: Path) -> None:
    """Verify that duplicate destination names are resolved with a suffix."""
    dest_dir = tmp_path / "pdf"
    dest_dir.mkdir()
    (dest_dir / "relatorio.pdf").write_text("existente", encoding="utf-8")

    novo = tmp_path / "relatorio.pdf"
    novo.write_text("novo", encoding="utf-8")

    result = organize_files(folder=tmp_path, file_type="pdf", dry_run=False)

    assert result.moved == 1
    assert (dest_dir / "relatorio.pdf").read_text(encoding="utf-8") == "existente"
    assert (dest_dir / "relatorio_1.pdf").read_text(encoding="utf-8") == "novo"
