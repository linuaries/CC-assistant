# CC-assistant

Automation for keeping Claude Code ready at the start of the day and each work block. The tool confirms VPN connectivity to the Singapore office, triggers `claude -p hi`, and retries on rate limits so usage resets land reliably on schedule.

## Features
- 3-tier VPN detection (whatismyipaddress.com → ipify → icanhazip) validated against `203.127.132.144`
- Scheduled activations with systemd timers for 05:00, 10:00, and 15:00 (UTC+8)
- Fixed 30-minute retry backoff on rate limits (up to 5 attempts) with explicit exit codes
- UTC+8-forced logging to `/var/log/claude-automation.log` using secure permissions
- Safe CLI invocation via subprocess list syntax (no shell expansion)

## Architecture
Flat Python layout with systemd orchestration:

```
[systemd timers]
      │
      ▼
[claude-activation@.service] --oneshot--> claude-activate.py (main)
      │                                        │
      │                                        ├─ retry_controller.execute_with_retry
      │                                        │    ├─ vpn_detector.check_vpn_connection (3-tier)
      │                                        │    ├─ claude_activator.activate_claude (CLI)
      │                                        │    └─ output_verifier.verify_activation
      │                                        └─ logger (UTC+8, file logging)
      ▼
/var/log/claude-automation.log
```

## Prerequisites
- Python 3.10+
- WSL2 with systemd available
- Claude Code CLI installed and on `PATH`
- Ability to reach https://whatismyipaddress.com/ via VPN (Cisco AnyConnect to Singapore office)

## Installation
1) Install dependencies:
```
pip install -r requirements.txt
```
2) Enable WSL2 systemd (if not already):
```
sudo tee /etc/wsl.conf <<'EOF'
[boot]
systemd=true
EOF
```
3) Create log file:
```
sudo touch /var/log/claude-automation.log && sudo chmod 666 /var/log/claude-automation.log
```
4) Enable lingering so user services survive logout:
```
loginctl enable-linger $USER
```
5) Install systemd units:
```
cp claude-activation@.service *.timer ~/.config/systemd/user/
```
6) Enable and start timers:
```
systemctl --user enable claude-activation-*.timer
systemctl --user start claude-activation-*.timer
```

## Usage
- Manual trigger for a slot:
```
python claude-activate.py 05:00
```
Or via systemd:
```
systemctl --user start claude-activation@05:00.service
```
- Check active timers:
```
systemctl --user list-timers "claude-activation-*"
```
- View logs (UTC+8 timestamps):
```
tail -n 50 /var/log/claude-automation.log
```
- View systemd journal logs:
```
journalctl --user -u claude-activation@05:00.service -f
```

## Exit Codes
- `0`: Activation success
- `1`: VPN disconnected/unverified
- `2`: Activation failed or unexpected error

## Troubleshooting
- **System has not been booted with systemd**: Re-enable systemd for WSL2 (see step 2) and restart WSL.
- **VPN detection fails**: Confirm VPN is connected to Singapore and that https://whatismyipaddress.com/ is reachable; fallbacks ipify/icanhazip are used automatically.
- **Activation hits rate limit**: Check `/var/log/claude-automation.log` for retry messages; the controller retries every 30 minutes up to 5 times.
- **Log file permission issues**: Ensure `/var/log/claude-automation.log` is writable by the user and remains at mode 600 after the service runs.
- **Debug systemd issues**:
  ```
  journalctl --user -u claude-activation@05:00.service -n 50
  systemctl --user status claude-activation@05:00.service
  ```

## Development & Testing
- Run the suite with coverage:
```
pytest
```
- Coverage threshold: 90%+ enforced via `pytest.ini`.

## Log Format
`[LEVEL] [YYYY-MM-DD HH:MM:SS] Message` (Asia/Shanghai timezone), persisted to `/var/log/claude-automation.log`.
