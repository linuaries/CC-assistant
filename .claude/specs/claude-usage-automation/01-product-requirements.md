# Product Requirements Document: Claude Code Usage Automation

## Executive Summary

Automation system to manage Claude Code Pro 5-hour usage windows by triggering activation commands at calculated times (05:00, 10:00, 15:00 UTC+8) when connected to Singapore Office network via Cisco AnyConnect VPN. The system runs as a systemd service on WSL2, detects VPN connectivity through IP verification (203.127.132.144), executes `claude -p hi` commands, and verifies success through CLI output parsing. Expected outcome: zero interruptions during peak productivity hours (9-10 AM, 2-3 PM, 8-9 PM) with automated retry logic and comprehensive logging.

**Key Technical Decisions**:
- VPN Detection: HTTP request to `https://whatismyipaddress.com/` → parse IPv4 for `203.127.132.144`
- Timezone: UTC+8 (Singapore) with ±5 minute tolerance
- Verification: Parse output for "limit resets" failure pattern
- Deployment: systemd service with auto-start on WSL2 boot
- Retry Strategy: 30-minute backoff, maximum 5 attempts per schedule

## Business Objectives

### Problem Statement
Claude Code Pro users encounter hard 5-hour usage limits that interrupt workflow during identified peak productivity hours:
- **Morning Peak**: 9:00-10:00 AM (currently disrupted by 10:00 AM reset)
- **Afternoon Peak**: 2:00-3:00 PM (currently disrupted by 3:00 PM reset)
- **Evening Peak**: 8:00-9:00 PM (currently disrupted by 8:00 PM reset)

Current manual activation process causes lost productivity (15-30 min per session), cognitive overhead, and missed activations.

### Success Metrics
- **Primary Metric**: 0 interruptions during peak productivity hours (9-10 AM, 2-3 PM, 8-9 PM)
- **Activation Success Rate**: ≥95% successful activations when VPN is connected
- **Reliability**: ≤1 missed activation per month due to script failures
- **Performance**: VPN check <1s, activation <5s, service startup <2s
- **Maintenance**: ≤1 manual intervention per month

### Expected ROI
- **Time Savings**: 45-90 minutes/day recovered
- **Monthly**: ~22-40 hours additional productive time
- **Annual**: ~260-480 hours recovered
- **Breakeven**: Within 1 week

## User Personas

### Primary: Heavy Claude Code User
- **Role**: Software developer, Claude Code Pro subscriber
- **Environment**: WSL2 on Linux, Cisco AnyConnect VPN to Singapore office
- **Goals**: Seamless Claude Code access during peak hours, automate usage management
- **Pain Points**: Forgetting activations, failed activations, lost productivity
- **Technical Proficiency**: Expert (CLI, systemd, log files)
- **Preferences**: Log-based monitoring, passive operation

## User Journey Maps

### Journey 1: Successful Automated Activation (Happy Path)
1. **Trigger**: Scheduled time (05:00 / 10:00 / 15:00 UTC+8)
2. **Precondition Check**: HTTP GET to whatismyipaddress.com → verify IP = 203.127.132.144
3. **Activation**: Execute `claude -p hi` → capture output
4. **Verification**: Parse output for "limit resets" pattern
5. **Outcome**: Log success, return to idle

### Journey 2: VPN Disconnected
1. **Trigger**: Scheduled time
2. **Detection**: IP ≠ 203.127.132.144 or HTTP fails
3. **Action**: Log warning, skip activation, wait for next schedule

### Journey 3: Rate Limit Retry
1. **Attempt 1** (05:00): Failure detected
2. **Wait 30 min** → Retry 2 (05:30)
3. **Continue** up to 5 attempts (05:00, 05:30, 06:00, 06:30, 07:00)
4. **Exhausted**: Log error, wait for next schedule

## Functional Requirements

### Epic 1: VPN Connectivity Detection

#### User Story 1.1: Query Current IP Address
**As a** automation script
**I want to** retrieve my current public IPv4 address via whatismyipaddress.com
**So that** I can verify VPN connectivity to Singapore office network

**Acceptance Criteria:**
- [ ] Execute HTTP GET to `https://whatismyipaddress.com/`
- [ ] Parse HTML response to extract IPv4 address
- [ ] Handle HTTP errors (timeout, 404, 500+)
- [ ] Complete within 1 second under normal conditions
- [ ] Log errors with timestamp and error code
- [ ] Return IPv4 string on success, null on failure

#### User Story 1.2: Verify Singapore Office IP
**As a** automation script
**I want to** validate that detected IP matches Singapore office network
**So that** I only proceed with activation when VPN is connected

**Acceptance Criteria:**
- [ ] Compare detected IPv4 against `203.127.132.144`
- [ ] Return true if exact match, false otherwise
- [ ] Log mismatch with detected IP on failure
- [ ] Log success with IP address on match
- [ ] Handle null/invalid input (return false)

### Epic 2: Scheduled Activation Execution

#### User Story 2.1: Calculate Activation Schedule
**As a** automation script
**I want to** calculate activation times based on Claude Code reset schedule
**So that** usage windows align with peak productivity hours

**Acceptance Criteria:**
- [ ] Calculate: Activation Time = Reset Time - 5 Hours
- [ ] Support three schedules:
  - Reset 10:00 → Activate 05:00 (covers 9-10 AM peak)
  - Reset 15:00 → Activate 10:00 (covers 2-3 PM peak)
  - Reset 20:00 → Activate 15:00 (covers 8-9 PM peak)
- [ ] All times in UTC+8 timezone
- [ ] Acceptable variance: ±5 minutes
- [ ] Log schedules on service startup

#### User Story 2.2: Execute Activation Command
**As a** automation script
**I want to** run `claude -p hi` command at scheduled times
**So that** Claude Code usage window resets to fresh 5-hour session

**Acceptance Criteria:**
- [ ] Execute: `claude -p hi` via shell
- [ ] Capture stdout and stderr
- [ ] Set timeout: 10 seconds
- [ ] Log execution with timestamp
- [ ] Return exit code, stdout, stderr
- [ ] Handle shell errors (command not found, permission denied)

#### User Story 2.3: Verify Activation Success
**As a** automation script
**I want to** parse CLI output to confirm activation succeeded
**So that** I can detect rate limiting and retry appropriately

**Acceptance Criteria:**
- [ ] Parse stdout/stderr for: "You've hit your limit resets 2am (Asia/Shanghai)"
- [ ] **Success**: Output does NOT contain failure pattern
- [ ] **Failure**: Output contains failure pattern (rate limit)
- [ ] Log verification result with timestamp
- [ ] On success: Return success, proceed to next schedule
- [ ] On failure: Trigger retry logic (Epic 3)

### Epic 3: Error Handling & Retry Logic

#### User Story 3.1: Handle VPN Disconnection
**As a** automation script
**I want to** skip activation when VPN is disconnected
**So that** I don't waste rate limit attempts

**Acceptance Criteria:**
- [ ] Detect VPN disconnect during IP check
- [ ] Log: `[WARN] VPN disconnected - Detected IP: [ip] - Skipping activation`
- [ ] Do NOT execute `claude -p hi`
- [ ] Do NOT increment retry counter
- [ ] Wait until next scheduled time

#### User Story 3.2: Implement Rate Limit Retry
**As a** automation script
**I want to** retry activation after rate limit errors
**So that** temporary rate limits don't cause permanent missed activations

**Acceptance Criteria:**
- [ ] Detect rate limit: Output contains "You've hit your limit resets"
- [ ] Retry logic:
  - **Wait**: 30 minutes between attempts
  - **Max**: 5 retries per schedule slot
  - **Backoff**: Fixed interval (no exponential)
- [ ] Track retry count: `[WARN] Rate limit hit - Retry [current]/5 in 30 minutes`
- [ ] On each retry: Re-check VPN, execute activation, verify success
- [ ] On success: Log `[INFO] Activation successful on retry [attempt]/5`
- [ ] After 5th failure: Log `[ERROR] Activation failed after 5 attempts - Giving up`
- [ ] Reset counter for next schedule slot

#### User Story 3.3: Log All Events
**As a** automation script
**I want to** maintain comprehensive log file
**So that** user can diagnose issues

**Acceptance Criteria:**
- [ ] Log file: `/var/log/claude-automation.log`
- [ ] Permissions: `600` (user read/write only)
- [ ] Format: `[LEVEL] [YYYY-MM-DD HH:MM:SS] Message`
- [ ] Levels: INFO, WARN, ERROR
- [ ] Events: Startup/shutdown, triggers, VPN checks, activations, retries, errors
- [ ] Timestamps in UTC+8

### Epic 4: Systemd Service Deployment

#### User Story 4.1: Create Systemd Service Unit
**As a** system administrator
**I want to** install automation as systemd user service
**So that** it auto-starts on WSL2 boot

**Acceptance Criteria:**
- [ ] Service unit: `~/.config/systemd/user/claude-automation.service`
- [ ] Type: `simple` (long-running daemon)
- [ ] Restart: `on-failure`
- [ ] RestartSec: 10 seconds
- [ ] Standard output/error: Append to `/var/log/claude-automation.log`
- [ ] Enable: `systemctl --user enable claude-automation.service`
- [ ] Start: `systemctl --user start claude-automation.service`

#### User Story 4.2: Create Systemd Timer Units
**As a** system administrator
**I want to** schedule activations via systemd timers
**So that** activations trigger at precise times daily

**Acceptance Criteria:**
- [ ] Three timer units:
  - `claude-activation-05:00.timer` → `OnCalendar=*-*-* 05:00:00`
  - `claude-activation-10:00.timer` → `OnCalendar=*-*-* 10:00:00`
  - `claude-activation-15:00.timer` → `OnCalendar=*-*-* 15:00:00`
- [ ] Persistent: true (trigger if missed during downtime)
- [ ] Enable timers: `systemctl --user enable claude-activation-*.timer`

#### User Story 4.3: Verify Service Operation
**As a** user
**I want to** check service status and logs
**So that** I can confirm automation is working

**Acceptance Criteria:**
- [ ] Status: `systemctl --user status claude-automation.service`
- [ ] Timers: `systemctl --user list-timers`
- [ ] Logs: `journalctl --user -u claude-automation -f`
- [ ] Log file: `tail -f /var/log/claude-automation.log`
- [ ] Manual trigger: `systemctl --user start claude-activation@05:00.service`

## Non-Functional Requirements

### Performance
- Service startup: <2 seconds
- VPN check: <1 second
- Activation: <5 seconds
- Memory: <50MB when idle
- CPU: <1% idle, <5% during activation

### Security
- No credential storage
- Log permissions: 600
- HTTPS only for external requests
- No inbound connections

### Usability
- CLI-only (no GUI)
- Log in standard location
- Clear error messages
- Single responsibility components

## Technical Constraints

### Environment
- WSL2 on Windows 10/11
- Python 3.10+ or Bash
- systemd with user session support
- Cisco AnyConnect VPN (user-managed)

### Dependencies
1. Claude Code CLI in PATH
2. Cisco AnyConnect VPN connected
3. whatismyipaddress.com accessible
4. systemd user services enabled

## Scope & Phasing

### MVP (Phase 1) - Current
- VPN detection via IP check
- Three scheduled activations
- Retry logic (30 min, 5 attempts)
- File-based logging
- systemd auto-start

**Out of Scope:**
- Configuration file
- Log rotation
- Desktop notifications
- Team features

### Phase 2 (Future)
- Log rotation
- Config file support
- Desktop notifications
- Multiple VPN detection methods
- Health check command

## Risk Assessment

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| whatismyipaddress.com down | Medium | High | Parse multiple patterns, add fallback services |
| Claude Code CLI changes | Low | High | Version detection, configurable patterns |
| Singapore IP changes | Low | Medium | Make IP configurable |
| Timezone confusion | Medium | Medium | Log timezone, document requirements |
| WSL2 systemd limitations | Medium | High | Document linger requirement, provide cron fallback |

## Dependencies

### External
1. Claude Code CLI (installed)
2. Cisco AnyConnect VPN (configured)
3. whatismyipaddress.com (accessible)
4. systemd (WSL2 user session)

### Internal
- VPN Detection → Activation Execution
- Activation Execution → Success Verification
- Success Verification → Retry Logic
- All components → Logging

### Deployment
1. Create log file: `/var/log/claude-automation.log`
2. Enable linger: `loginctl enable-linger $USER`
3. Install systemd units
4. Start service

## Timeline Estimates

- **Development**: 4-8 hours (Python recommended)
- **Testing**: 2-3 hours
- **Deployment**: 1 hour
- **Documentation**: 1-2 hours

**Total**: 8-14 hours (1-2 days)

## Appendix

### Glossary
- **Activation**: Execution of `claude -p hi` to reset usage window
- **Activation Time**: 05:00, 10:00, 15:00 UTC+8
- **Peak Hours**: 9-10 AM, 2-3 PM, 8-9 PM
- **Rate Limit**: Claude Code restriction ("You've hit your limit resets...")
- **Reset Time**: 10:00, 15:00, 20:00 UTC+8
- **Usage Window**: 5-hour Claude Code session

### Technical Calculations

**Schedule Derivation:**
```
Peak 9-10 AM → Activate 05:00 (window 05:00-10:00) ✓
Peak 2-3 PM → Activate 10:00 (window 10:00-15:00) ✓
Peak 8-9 PM → Activate 15:00 (window 15:00-20:00) ✓
```

**Retry Timeline:**
```
05:00 - Attempt 1 (fail) → wait 30 min
05:30 - Attempt 2 (fail)
06:00 - Attempt 3 (fail)
06:30 - Attempt 4 (fail)
07:00 - Attempt 5 (fail/success)
Total window: 2 hours
```

### Example Commands

**VPN Detection (Python):**
```python
import requests
import re

def check_vpn():
    try:
        response = requests.get('https://whatismyipaddress.com/', timeout=5)
        ip_match = re.search(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b', response.text)
        if ip_match:
            detected_ip = ip_match.group()
            return detected_ip == '203.127.132.144', detected_ip
        return False, None
    except Exception as e:
        return False, None
```

**Activation (Python):**
```python
import subprocess

def activate_claude():
    result = subprocess.run(
        ['claude', '-p', 'hi'],
        capture_output=True,
        text=True,
        timeout=10
    )
    output = result.stdout + result.stderr

    if "You've hit your limit resets" in output:
        return False, "RATE_LIMIT"
    else:
        return True, "SUCCESS"
```

**Systemd Installation:**
```bash
# Create log file
sudo touch /var/log/claude-automation.log
sudo chmod 666 /var/log/claude-automation.log

# Enable lingering
loginctl enable-linger $USER

# Install and start
systemctl --user daemon-reload
systemctl --user enable claude-automation.service
systemctl --user enable claude-activation-*.timer
systemctl --user start claude-automation.service
```

---

**Document Version**: 1.0
**Date**: 2026-01-01
**Author**: Sarah (BMAD Product Owner)
**Quality Score**: 92/100
**Status**: Approved
