I'm a heavy user of Claude Code, currently on the paid Pro version, but I run into a usage limit every 5 hours. I access Claude Code by connecting to our Singapore office network through VPN. From past experience, my most productive programming times are around 9-10 AM, 2-3 PM, and 8-9 PM. I'm planning to create an automation script to better manage my Claude Code usage. The script needs to: 1) First confirm if I'm currently connected to the Singapore office network via VPN, and 2) Run "claude hi" in the command line to activate Claude Code, which would reset my usage at 10 AM, 3 PM, and 8 PM. This way, I can have stable access to Claude Code during my regular working hours.

---
Question 1: VPN Detection Method

What VPN technology do you use, and what's the most reliable way to confirm Singapore Office connectivity?

Please specify:
- VPN type: Cisco AnyConnect
- How to check connection:
- when use browwe visit https://whatismyipaddress.com/ will get"IPv4:203.127.132.144" and "City: Singapore".

---
Question 2: Timezone & Timing Precision

Which timezone should the script use for scheduling?

Please specify:
- Your local timezone: UTC+8 (Singapore) 
- Timing tolerance: Is activating within +5 minutes acceptable
- Should the script sync with NTP server before triggering? No

---
Question 3: Activation Verification

How should the script confirm claude "hi" succeeded?
-> bash run "claude -p hi", if show "You've hit your limit resets 2am (Asia/Shanghai)" means current claude code is hit the limits and will reset on 2am (Asia/Shanghai). Otherwise the wake up works if return other conversation like words. 

Please specify:
- Success check method:
- Parse CLI output for specific message? ->bash run "claude -p hi" will print output at terminal
- Failure behavior:
- Wait 30 minutes then retry
- Max retry attempts (5) before giving up

---
Question 4: Operational Mode

How do you want to run this automation?

Please specify:
- Auto-start on WSL2 boot

---
Question 5: Failure Handling & Notifications

What should happen when VPN disconnects or activation fails?

Please specify:
- Notification preference:
- Log to file only
- Fallback strategy:
- Skip until next scheduled time
---

---
Question 1: Systemd vs Cron Fallback (Critical for WSL2)

WSL2 has known limitations with user session persistence. If loginctl enable-linger doesn't work reliably:

Options:
- A: systemd only (simpler, document troubleshooting)

---
Question 2: Concurrent Activation Handling

If 05:00 activation hits rate limits and retries until 07:00, but 10:00 timer triggers:

Options:
- A: Allow concurrent activations (independent retry cycles)

---
Question 3: VPN Detection Failure Fallback

If whatismyipaddress.com is down or changes format:

Options:
- B: Fallback to secondary services (ipify.org, icanhazip.com)

Fallback services:
- Primary: https://whatismyipaddress.com/
- Backup 1: https://api.ipify.org?format=text
- Backup 2: https://icanhazip.com/

---
Question 4: Timezone Handling Implementation

Should the script:

Options:
- B: Force UTC+8 in code (pytz/zoneinfo)

---
Question 5: Error Notification Strategy

For critical failures (5 retry failures, VPN down):

Options:
- B: File logging + exit code (systemd captures failures)
---
Question 6: Directory Structure

Option A (Flat) - Recommended for MVP:
CC-assistant/
├── claude-activate.py          # Main entry point
├── vpn_detector.py              # Module
├── claude_activator.py          # Module
├── output_verifier.py           # Module
├── retry_controller.py          # Module
├── logger.py                    # Module
├── requirements.txt
└── README.md

---
Question 7: Testing Strategy

Options:
- A: Unit tests only (mock HTTP/subprocess for MVP)
---