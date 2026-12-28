
# file-organizer

CLI em Python para organizar arquivos de uma pasta raiz em subpastas por extensão, com validação de entrada, prévia segura (`--dry-run`), filtro por extensão (`--type`), saída formatada com **Rich**, registro em log via `logging`, suíte de testes com **pytest** e checagem estática de tipos com **mypy**.

## Visão geral

O projeto nasceu como uma aplicação CLI baseada na estrutura de um organizador de arquivos por extensão, adaptada para:

- Layout `src/` empacotado com `hatchling` e gerenciado por **uv**.
- Entrypoint de console `organizer` (`file_organizer.cli:main`).
- Tratamento de colisões de nomes (`_1`, `_2`, ...), ignorando diretórios e links simbólicos.
- Separação entre validação (`validators.py`), execução (`operations.py`) e interface de linha de comando (`cli.py`).
- Fluxo de versionamento colocated com **Jujutsu (`jj --colocate`)** e Git.

## Estrutura do repositório

```text
file-organizer/
├── pyproject.toml
├── uv.lock
├── README.md
├── .gitignore
├── src/
│   └── file_organizer/
│       ├── __init__.py
│       ├── cli.py          # Parser argparse, resumo em tabela Rich e orquestração
│       ├── operations.py   # Varredura, resolução de colisões, Rich Progress e logging
│       └── validators.py   # Validação de diretório e normalização de extensões
└── tests/
    └── test_organizer.py # Testes unitários e de integração com tmp_path
```

## Requisitos e instalação

- **Python**: `>= 3.12` (testado com Python 3.15 no ambiente gerenciado pelo `uv`).
- **uv**: responsável por criar/sincronizar `.venv` sem depender de instalação global de Python.

Instalação padrão (runtime + `rich`):

```powershell
uv sync
```

Instalação com ferramentas de desenvolvimento (`pytest` e `mypy`):

```powershell
uv sync --group dev
```

## Uso da CLI

Execução via `uv run`:

```powershell
uv run organizer --help
```

### Opções disponíveis

| Flag                 | Obrigatória | Padrão           | Descrição                                                    |
| :------------------- | :----------: | :---------------- | :------------------------------------------------------------- |
| `--folder FOLDER`  |     Sim     | —                | Pasta contendo os arquivos a serem organizados.                |
| `--type FILE_TYPE` |     Não     | Todos             | Filtra por extensão (ex.: `pdf`, `.PDF`, `jpg`).        |
| `--dry-run`        |     Não     | `false`         | Simula a movimentação e exibe o resumo sem alterar arquivos. |
| `--log LOG`        |     Não     | `organizer.log` | Caminho do arquivo de log de execução.                       |
| `-h`, `--help`   |     Não     | —                | Exibe a ajuda e encerra.                                       |

### Exemplos práticos (PowerShell / Windows 11)

```powershell
# 1. Prévia de tudo o que seria movido
uv run organizer --folder "$env:USERPROFILE\Downloads" --dry-run

# 2. Prévia filtrando apenas PDFs
uv run organizer --folder "$env:USERPROFILE\Downloads" --type pdf --dry-run

# 3. Execução real gravando log fora do repositório
uv run organizer `
  --folder "$env:USERPROFILE\Downloads" `
  --log "$env:TEMP\file-organizer\organizer.log"
```

## Comportamento e regras de segurança

- **Apenas nível raiz da pasta**: `operations.py` itera sobre `folder.iterdir()` e considera apenas arquivos regulares (`is_file()` e `not is_symlink()`).
- **Normalização de extensão**: `validators.py` remove espaços e ponto inicial e converte para minúsculas (`.PDF` -> `pdf`), rejeitando separadores de caminho (`/` ou `\`) e entradas inválidas como `.`.
- **Colisão de nomes**: se `<extensao>/<nome>.<ext>` já existir, o destino recebe sufixo incremental (`<nome>_1.<ext>`, `<nome>_2.<ext>`, ...), preservando o arquivo existente.
- **Erros de E/S e permissões**: falhas em `mkdir` ou `shutil.move` são contabilizadas em `errors`, exibidas no console e registradas como `ERROR` no log sem abortar o restante do lote.
- **Artefatos fora do VCS**: recomenda-se manter `organizer.log`, `logs/` e `.pytest_cache/` no `.gitignore` para não sujar o histórico do repositório.

## Qualidade, testes e tipagem

```powershell
uv run pytest -v
uv run mypy src tests
```

## Automação agendada (Windows 11 — Task Scheduler)

Para evitar dependência de diretório de trabalho ou de `PATH` interativo no Agendador de Tarefas:

- **Programa/script**: caminho completo de `uv.exe` (ex.: `Get-Command uv | Select-Object -ExpandProperty Source`).
- **Argumentos**:

```text
run --project D:\reposground\personal\file-organizer organizer --folder C:\Users\<usuario>\Downloads --log C:\Users\<usuario>\AppData\Local\Temp\file-organizer\organizer.log
```

## Workflow com Git e Jujutsu (`jj --colocate`)

```powershell
# Conferir alterações da cópia de trabalho
jj status

# Registrar README.md e avançar o bookmark main
jj commit -m "docs: add detailed README for file-organizer CLI"
jj bookmark set main -r @-

# Conferir histórico e assinatura
jj log -r "@ | @-"
git log -n 1 --show-signature

# Publicar no remoto GitHub
jj git push --bookmark main
```
