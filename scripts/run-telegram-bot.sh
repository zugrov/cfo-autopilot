#!/usr/bin/env bash
# Запуск Telegram-бота в режиме polling (локальная разработка)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
POETRY="${POETRY:-$HOME/.local/bin/poetry}"

cd "$REPO_ROOT/backend"
PYTHONPATH="$REPO_ROOT:$REPO_ROOT/backend" "$POETRY" run python -m bot.digest
