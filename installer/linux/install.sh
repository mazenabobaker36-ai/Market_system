#!/usr/bin/env bash
# Adds Supermarket POS to the applications menu for the current user.
# Run from inside the extracted folder:  ./install.sh
set -e
APP_DIR="$(cd "$(dirname "$0")" && pwd)"
DESKTOP_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
mkdir -p "$DESKTOP_DIR"
cat > "$DESKTOP_DIR/supermarket-pos.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Supermarket POS
Name[ar]=نظام نقاط البيع
Exec="$APP_DIR/supermarket_pos"
Icon=$APP_DIR/app_icon.ico
Terminal=false
Categories=Office;Finance;
DESKTOP
chmod +x "$APP_DIR/supermarket_pos"
echo "Supermarket POS was added to your applications menu."
