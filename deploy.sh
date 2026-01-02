#!/bin/bash
# CC-assistant deployment script
# Automates WSL2 systemd setup and timer activation

set -e

PROJECT_DIR="/home/aistudio/AGENTs/CC-assistant"
LOG_FILE="/var/log/claude-automation.log"
SYSTEMD_USER_DIR="$HOME/.config/systemd/user"

echo "=== CC-assistant Deployment Script ==="
echo ""

# Step 1: Check Python version
echo "[1/7] Checking Python version..."
python_version=$(python3 --version | awk '{print $2}')
echo "Found Python $python_version"

# Step 2: Install Python dependencies
echo "[2/7] Installing Python dependencies..."
pip install -q -r "$PROJECT_DIR/requirements.txt"
echo "Dependencies installed"

# Step 3: Enable WSL2 systemd
echo "[3/7] Enabling WSL2 systemd..."
if [ ! -f /etc/wsl.conf ]; then
    echo "Creating /etc/wsl.conf..."
    sudo tee /etc/wsl.conf > /dev/null <<'EOF'
[boot]
systemd=true
EOF
    echo "WSL2 systemd enabled (restart WSL2 required: wsl --shutdown from Windows)"
else
    echo "/etc/wsl.conf already exists"
fi

# Step 4: Create log file
echo "[4/7] Creating log file..."
if [ ! -f "$LOG_FILE" ]; then
    sudo touch "$LOG_FILE"
    sudo chmod 666 "$LOG_FILE"
    sudo chown $USER:$USER "$LOG_FILE"
    echo "Log file created: $LOG_FILE"
else
    echo "Log file already exists: $LOG_FILE"
fi

# Step 5: Enable lingering
echo "[5/7] Enabling lingering for user services..."
loginctl enable-linger $USER
echo "Lingering enabled"

# Step 6: Install systemd units
echo "[6/7] Installing systemd units..."
mkdir -p "$SYSTEMD_USER_DIR"
cp "$PROJECT_DIR/claude-activation@.service" "$SYSTEMD_USER_DIR/"
cp "$PROJECT_DIR/"*.timer "$SYSTEMD_USER_DIR/"
systemctl --user daemon-reload
echo "Systemd units installed"

# Step 7: Enable and start timers
echo "[7/7] Enabling and starting timers..."
systemctl --user enable claude-activation-05:00.timer
systemctl --user enable claude-activation-10:00.timer
systemctl --user enable claude-activation-15:00.timer
systemctl --user start claude-activation-05:00.timer
systemctl --user start claude-activation-10:00.timer
systemctl --user start claude-activation-15:00.timer
echo "Timers enabled and started"

echo ""
echo "=== Deployment Complete ==="
echo ""
echo "Next steps:"
echo "1. If WSL2 systemd was just enabled, restart WSL2: wsl --shutdown (from PowerShell)"
echo "2. Verify timers: systemctl --user list-timers"
echo "3. View logs: tail -f $LOG_FILE"
echo "4. Manual test: systemctl --user start claude-activation@05:00.service"
echo ""
