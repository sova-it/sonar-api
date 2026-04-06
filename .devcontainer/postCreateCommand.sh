#!/bin/bash
set -e

mkdir -p "$HOME/.config/fish"
cp .devcontainer/.config/starship.toml ~/.config/starship.toml

echo 'starship init fish | source' >> "$HOME/.config/fish/config.fish"

# --- Install Python requirements if pip exists ---
if command -v pip3 >/dev/null 2>&1; then
    echo "Installing Python requirements via pip3..."
    pip3 install -r requirements.txt
elif command -v pip >/dev/null 2>&1; then
    echo "Installing Python requirements via pip..."
    pip install -r requirements.txt
else
    echo "pip not found; skipping requirements.txt installation."
fi

pip install -r requirements.txt