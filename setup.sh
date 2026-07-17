#!/bin/bash
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KEY_DIR="$HOME/.config/hold-space-transcribe"
KEY_FILE="$KEY_DIR/api_key"

echo "Installing dependencies..."
sudo apt install -y python3-pynput alsa-utils libnotify-bin xdotool

mkdir -p "$KEY_DIR"
if [ ! -s "$KEY_FILE" ]; then
    echo ""
    echo "Get an API key at https://openrouter.ai/settings/keys"
    read -rsp "Paste your OpenRouter API key: " key
    echo ""
    echo -n "$key" > "$KEY_FILE"
    chmod 600 "$KEY_FILE"
fi

mkdir -p "$HOME/.config/autostart"
cat > "$HOME/.config/autostart/hold-space-transcribe.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Hold-Space Transcribe
Exec=python3 $DIR/hold-space-transcribe.py
X-GNOME-Autostart-enabled=true
EOF

echo ""
echo "Done. Runs automatically on next login."
echo "To start it now: python3 $DIR/hold-space-transcribe.py &"
echo ""
echo "Note: transcription is hardcoded to Hebrew (SYSTEM_PROMPT in hold-space-transcribe.py)."
echo "If you speak another language, edit SYSTEM_PROMPT and remove 'in Hebrew' first — see README."
