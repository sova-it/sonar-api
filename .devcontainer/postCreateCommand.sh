#!/bin/bash
set -e


mkdir -p ~/.config
cp .devcontainer/.config/starship.toml ~/.config/starship.toml

USER_SHELL=$(basename "$SHELL")

case "$USER_SHELL" in
  fish)
    mkdir -p ~/.config/fish/conf.d
    echo 'starship init fish | source' > ~/.config/fish/conf.d/starship.fish
    ;;
  zsh)
    echo 'eval "$(starship init zsh)"' >> ~/.zshrc
    ;;
  bash|sh)
    echo 'eval "$(starship init bash)"' >> ~/.bashrc
    ;;
esac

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
