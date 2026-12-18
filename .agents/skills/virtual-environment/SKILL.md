---
name: virtual-environment
description: Run Python commands in the Poetry-managed virtual environment for bots-factory. Use when running terminal commands, installing dependencies, tests, scripts, or any Python tooling in this repository.
---

# Virtual Environment

This project uses Poetry for dependencies and the virtual environment.

## Running commands

Prefer `poetry run` so commands use the project venv without manual activation:

```bash
poetry run python src/bots/sport_home_bot/main.py
poetry run pytest
```

For an interactive shell inside the venv:

```bash
poetry shell
```

## Manual activation (Windows)

When you need to `source` the venv directly (for example in Git Bash), use:

```bash
source C:/Users/adm/AppData/Local/pypoetry/Cache/virtualenvs/bots-factory-vO0TeJh4-py3.14/Scripts/activate
```

Update this path if Poetry recreates the environment (`poetry env info -p` shows the current location).

## Dependencies

```bash
poetry install          # install/sync dependencies
poetry add <package>    # add a dependency
```
