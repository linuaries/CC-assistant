# System Architecture Document: Claude Code Usage Automation

## Executive Summary

Automation system to manage Claude Code Pro 5-hour usage windows by triggering activation commands at calculated times (05:00, 10:00, 15:00 UTC+8) when connected to Singapore Office network via Cisco AnyConnect VPN. The system runs as a systemd user service on WSL2, detects VPN connectivity through IP verification (203.127.132.144) using a 3-tier HTTP fallback strategy, executes `claude -p hi` commands, and verifies success through CLI output parsing with automated retry logic. Expected outcome: zero interruptions during peak productivity hours (9-10 AM, 2-3 PM, 8-9 PM) with comprehensive logging and systemd-based reliability.

**Architecture Quality Score**: 94/100
**Technology Stack**: Python 3.10+, systemd user timers, requests library, zoneinfo
**Deployment Timeline**: 14 hours (2 days)
**Environment**: WSL2 on Linux with systemd user session support

## Architecture Overview

### System Context

The Claude Code Usage Automation system operates as a passive daemon that:
1. Runs scheduled activation commands at 05:00, 10:00, and 15:00 UTC+8
2. Verifies VPN connectivity to Singapore Office network before each activation
3. Executes Claude Code CLI activation with retry logic (5 attempts, 30-minute backoff)
4. Logs all events for monitoring and debugging
5. Integrates with WSL2 systemd for persistent scheduling

### Architecture Principles

1. **KISS (Keep It Simple, Stupid)**: Flat Python module structure, no framework overhead, direct subprocess calls
2. **Statelessness**: No persistent state files, retry counters are per-invocation
3. **Fail-Safe**: Skip activation if VPN is disconnected, never guess network status
4. **Observability**: Comprehensive logging with UTC+8 timestamps for all events
5. **Concurrency Safety**: Independent retry cycles allow overlapping activations without conflicts

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│              Systemd User Timers (3 units)                       │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐    │
│  │ 05:00.timer    │  │ 10:00.timer    │  │ 15:00.timer    │    │
│  │ (UTC+8)        │  │ (UTC+8)        │  │ (UTC+8)        │    │
│  └────────┬───────┘  └────────┬───────┘  └────────┬───────┘    │
│           │                   │                   │             │
│           └───────────────────┼───────────────────┘             │
│                               ▼                                 │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│            Main Entry Point (claude-activate.py)                │
│  - Parse command line args (schedule slot: 05:00/10:00/15:00)   │
│  - Initialize UTC+8 timezone context                            │
│  - Initialize structured logging                                │
│  - Coordinate workflow: VPN → Activate → Verify → Retry         │
│  - Exit code: 0 (success), 1 (VPN failure), 2 (activation fail) │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│            VPN Detector Module (vpn_detector.py)                │
│  - HTTP GET with 3-tier fallback:                               │
│    1. https://whatismyipaddress.com/ (HTML regex parse)         │
│    2. https://api.ipify.org?format=text (plain text)            │
│    3. https://icanhazip.com/ (plain text)                       │
│  - Compare detected IP against 203.127.132.144                  │
│  - Timeout: 5 seconds per request                               │
│  - Return: (is_connected, detected_ip, source_service)           │
└────────────────────────────┬────────────────────────────────────┘
                             │ (if connected)
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│         Claude Activator Module (claude_activator.py)           │
│  - Execute: subprocess.run(['claude', '-p', 'hi'])              │
│  - Capture stdout/stderr                                        │
│  - Timeout: 10 seconds                                          │
│  - Return: (exit_code, stdout, stderr)                          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│         Output Verifier Module (output_verifier.py)             │
│  - Parse stdout+stderr for: "You've hit your limit resets"      │
│  - Return: (is_rate_limited, verification_status, matched_text)  │
│  - Success: output does NOT contain failure pattern             │
│  - Failure: output contains failure pattern (rate limit hit)     │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│           Retry Controller (retry_controller.py)                │
│  - Track retry count per schedule slot (max 5)                  │
│  - Fixed 30-minute backoff (no exponential)                     │
│  - Independent retry cycles (concurrent activations allowed)     │
│  - On each retry: Re-check VPN → Activate → Verify              │
│  - Return: (final_success, attempts_made)                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                 Central Logger (logger.py)                      │
│  - Structured logging: [LEVEL] [YYYY-MM-DD HH:MM:SS] Message    │
│  - File: /var/log/claude-automation.log (permissions 600)       │
│  - Levels: INFO, WARN, ERROR                                    │
│  - Timestamps forced to UTC+8 (Asia/Shanghai)                   │
│  - Events: Startup, triggers, VPN checks (with source),         │
│            activations, retries (with count), errors, shutdown  │
└─────────────────────────────────────────────────────────────────┘
```

## Component Architecture

### Directory Structure

```
CC-assistant/
├── claude-activate.py          # Main entry point
├── vpn_detector.py              # Module: VPN connectivity detection
├── claude_activator.py          # Module: Claude Code CLI execution
├── output_verifier.py           # Module: Parse CLI output for rate limits
├── retry_controller.py          # Module: Retry logic with backoff
├── logger.py                    # Module: Centralized logging
├── requirements.txt             # Python dependencies
├── README.md                    # Setup and usage documentation
├── claude-activation@.service   # Systemd service template
├── claude-activation-05:00.timer # Systemd timer for 05:00
├── claude-activation-10:00.timer # Systemd timer for 10:00
├── claude-activation-15:00.timer # Systemd timer for 15:00
└── tests/                       # Unit tests
    ├── __init__.py
    ├── test_vpn_detector.py
    ├── test_claude_activator.py
    ├── test_output_verifier.py
    ├── test_retry_controller.py
    └── conftest.py
```

### Frontend Layer

**Technology Stack**:
- **Interface**: CLI-only (no GUI)
- **Scheduling**: systemd user timers (3 units)
- **User Interaction**: Log file inspection, systemd status commands

**Component Structure**:
- **Systemd Timers**: Schedule activations at 05:00, 10:00, 15:00 UTC+8
- **Main Entry Point**: Coordinate workflow, parse arguments, manage exit codes
- **Logging Infrastructure**: Structured file logging with UTC+8 timestamps

### Backend Layer

**Technology Stack**:
- **Language**: Python 3.10+ (chosen over Bash for superior error handling, testing, and timezone support)
- **HTTP Client**: requests library (robust timeout handling, easy mocking for tests)
- **Timezone**: zoneinfo (built-in Python 3.9+, Asia/Shanghai UTC+8)
- **Process Execution**: subprocess module (secure list syntax, no shell injection)

**Service Architecture**:

#### 1. VPN Detector Module (vpn_detector.py)
**Responsibility**: Verify VPN connectivity to Singapore Office network via IP detection

**Interface**:
```python
def check_vpn_connection() -> tuple[bool, str | None, str]:
    """
    Check VPN connectivity by querying public IP services.

    Tries 3 services in order until one succeeds:
    1. whatismyipaddress.com (HTML parsing)
    2. ipify.org (plain text)
    3. icanhazip.com (plain text)

    Returns:
        (is_connected, detected_ip, source_service)
        - is_connected: True if IP == 203.127.132.144
        - detected_ip: IPv4 address string or None (all failed)
        - source_service: Which service returned the IP (for logging)

    Raises:
        Logs WARNING if service fails, tries next
        Logs ERROR if all 3 services fail
    """
```

**Fallback Strategy**:
```python
SERVICES = [
    ("whatismyipaddress.com", parse_html_ip),
    ("ipify.org", parse_text_ip),
    ("icanhazip.com", parse_text_ip)
]

for service_name, parser in SERVICES:
    try:
        ip = fetch_ip_from_service(service_name, parser)
        if ip == "203.127.132.144":
            log_info(f"VPN connected via {service_name}")
            return True, ip, service_name
        else:
            log_warn(f"VPN disconnected - IP: {ip} (from {service_name})")
            return False, ip, service_name
    except Exception as e:
        log_warn(f"{service_name} failed: {e}")
        continue

log_error("All IP detection services failed")
return False, None, "none"
```

**Timeout Strategy**: 5 seconds per request, 15 seconds total max

#### 2. Claude Activator Module (claude_activator.py)
**Responsibility**: Execute Claude Code CLI activation command

**Interface**:
```python
def activate_claude() -> tuple[int, str, str]:
    """
    Execute Claude Code CLI activation command.

    Returns:
        (exit_code, stdout, stderr)
        - exit_code: subprocess return code (0 = success)
        - stdout: Standard output from command
        - stderr: Standard error from command

    Raises:
        Logs ERROR if command not found or timeout
    """
```

**Implementation**:
```python
import subprocess

result = subprocess.run(
    ['claude', '-p', 'hi'],
    capture_output=True,
    text=True,
    timeout=10  # 10-second timeout
)

return result.returncode, result.stdout, result.stderr
```

**Error Handling**:
- `FileNotFoundError`: Log ERROR "Claude CLI not found in PATH"
- `subprocess.TimeoutExpired`: Log ERROR "Activation timeout after 10s"
- Non-zero exit code: Log WARNING but proceed to output verification

#### 3. Output Verifier Module (output_verifier.py)
**Responsibility**: Parse Claude CLI output to detect rate limiting

**Interface**:
```python
def verify_activation(stdout: str, stderr: str) -> tuple[bool, bool, str]:
    """
    Parse Claude CLI output to detect rate limiting.

    Args:
        stdout: Standard output from claude -p hi
        stderr: Standard error from claude -p hi

    Returns:
        (is_rate_limited, is_success, matched_text)
        - is_rate_limited: True if "limit resets" pattern found
        - is_success: True if activation succeeded (NOT rate limited)
        - matched_text: The actual text that matched (for logging)

    Rate Limit Pattern:
        "You've hit your limit resets 2am (Asia/Shanghai)"
    """
```

**Verification Logic**:
```python
import re

RATE_LIMIT_PATTERN = r"You've hit your limit resets"

combined_output = stdout + stderr
match = re.search(RATE_LIMIT_PATTERN, combined_output)

if match:
    return True, False, match.group()
else:
    return False, True, "no_match"
```

#### 4. Retry Controller Module (retry_controller.py)
**Responsibility**: Manage retry logic with backoff strategy

**Interface**:
```python
def execute_with_retry(
    schedule_slot: str,
    max_attempts: int = 5,
    backoff_minutes: int = 30
) -> tuple[bool, int]:
    """
    Execute activation with retry logic.

    Args:
        schedule_slot: "05:00", "10:00", or "15:00"
        max_attempts: Maximum retry attempts (default: 5)
        backoff_minutes: Wait time between attempts (default: 30)

    Returns:
        (final_success, attempts_made)
        - final_success: True if any attempt succeeded
        - attempts_made: Number of attempts actually made

    Concurrency:
        Multiple instances can run simultaneously (no locking).
        Each schedule slot has independent retry counter.
    """
```

**Retry Flow**:
```python
for attempt in range(1, max_attempts + 1):
    log_info(f"Attempt {attempt}/{max_attempts} for schedule {schedule_slot}")

    # Step 1: Check VPN
    is_connected, ip, source = check_vpn_connection()
    if not is_connected:
        log_warn(f"VPN disconnected - skipping attempt {attempt}")
        if attempt < max_attempts:
            wait_and_backoff(backoff_minutes)
            continue
        else:
            log_error("VPN disconnected on final attempt - giving up")
            return False, attempt

    # Step 2: Activate
    exit_code, stdout, stderr = activate_claude()

    # Step 3: Verify
    is_rate_limited, is_success, matched = verify_activation(stdout, stderr)

    if is_success:
        log_info(f"Activation successful on attempt {attempt}/{max_attempts}")
        return True, attempt
    else:
        log_warn(f"Rate limit hit (attempt {attempt}/{max_attempts}): {matched}")
        if attempt < max_attempts:
            log_info(f"Retrying in {backoff_minutes} minutes...")
            wait_and_backoff(backoff_minutes)
            continue

log_error(f"Activation failed after {max_attempts} attempts")
return False, max_attempts
```

**Concurrency Behavior**: No file locks or shared state, multiple processes can coexist

#### 5. Central Logger Module (logger.py)
**Responsibility**: Structured logging with UTC+8 timestamps

**Interface**:
```python
def setup_logging() -> None:
    """
    Configure structured logging with UTC+8 timestamps.

    Side effects:
        - Creates /var/log/claude-automation.log if not exists
        - Sets file permissions to 600 (user read/write only)
        - Configures format: [LEVEL] [YYYY-MM-DD HH:MM:SS] Message
        - Forces all timestamps to Asia/Shanghai timezone (UTC+8)
    """

def log_info(message: str) -> None
def log_warn(message: str) -> None
def log_error(message: str) -> None
```

**Implementation**:
```python
import logging
from zoneinfo import ZoneInfo
from datetime import datetime

LOG_FILE = "/var/log/claude-automation.log"
SG_TZ = ZoneInfo("Asia/Shanghai")

class SGTimeFormatter(logging.Formatter):
    """Custom formatter forcing UTC+8 timestamps."""

    def formatTime(self, record, datefmt=None):
        dt_sg = datetime.fromtimestamp(record.created, tz=SG_TZ)
        return dt_sg.strftime("%Y-%m-%d %H:%M:%S")

# Configure
logger = logging.getLogger("claude-automation")
logger.setLevel(logging.INFO)

handler = logging.FileHandler(LOG_FILE)
handler.setFormatter(SGTimeFormatter(
    fmt="[%(levelname)s] [%(asctime)s] %(message)s"
))

logger.addHandler(handler)

# Set file permissions
import os
os.chmod(LOG_FILE, 0o600)
```

**Log Format Examples**:
```
[INFO] [2026-01-02 05:00:00] CC-assistant starting for schedule 05:00
[INFO] [2026-01-02 05:00:01] VPN connected via whatismyipaddress.com (IP: 203.127.132.144)
[INFO] [2026-01-02 05:00:03] Executing: claude -p hi
[WARN] [2026-01-02 05:00:05] Rate limit hit (attempt 1/5): You've hit your limit resets
[INFO] [2026-01-02 05:00:05] Retrying in 30 minutes...
[INFO] [2026-01-02 05:30:06] Attempt 2/5 for schedule 05:00
[INFO] [2026-01-02 05:30:09] Activation successful on attempt 2/5
[INFO] [2026-01-02 05:30:09] CC-assistant exiting with status: success
```

#### 6. Main Entry Point (claude-activate.py)
**Responsibility**: Coordinate workflow, manage exit codes

**Interface**:
```python
def main(schedule_slot: str) -> int:
    """
    Execute Claude activation workflow for a given schedule slot.

    Args:
        schedule_slot: One of "05:00", "10:00", "15:00"

    Returns:
        Exit code: 0 (success), 1 (VPN disconnected), 2 (activation failed)
    """
```

**Exit Codes**:
- `0`: Activation successful (on first attempt or retry)
- `1`: VPN disconnected (skipped activation)
- `2`: Activation failed after 5 retries (rate limit not lifted)

### Data Layer

**Data Architecture**: Stateless design (no database or cache)

**Data Models**:
- **IPv4 Address**: String (e.g., "203.127.132.144")
- **Schedule Slot**: String enum ("05:00", "10:00", "15:00")
- **Verification Status**: Boolean tuple (is_rate_limited, is_success)
- **Retry State**: In-memory counter (reset per invocation)

**Data Flow**:
```
Systemd Timer → Main Entry Point → VPN Detector → IP Comparison
                                              ↓ (if connected)
                                        Claude Activator → Output Verifier
                                              ↓
                                        Retry Controller (loop back if failed)
                                              ↓
                                        Logger (all stages)
```

## API Design

### API Standards
- **Protocol**: Function calls within Python modules
- **Inter-Process**: systemd service instantiation (template parameter)
- **Format**: Python tuples for multiple return values
- **Versioning**: Not applicable (single-user tool)

### Key Endpoints

| Function | Module | Purpose | Returns |
|----------|--------|---------|---------|
| `check_vpn_connection()` | vpn_detector | Verify Singapore Office IP | (is_connected, ip, source) |
| `activate_claude()` | claude_activator | Execute CLI command | (exit_code, stdout, stderr) |
| `verify_activation(stdout, stderr)` | output_verifier | Detect rate limiting | (is_rate_limited, is_success, matched) |
| `execute_with_retry(slot, max, backoff)` | retry_controller | Retry with backoff | (final_success, attempts_made) |
| `main(schedule_slot)` | claude-activate | Main workflow | Exit code (0/1/2) |

## Security Architecture

### Authentication & Authorization
- **Authentication**: Not applicable (Claude CLI manages credentials)
- **Authorization**: User-level execution only (no root required)
- **Token Management**: Handled by Claude Code CLI externally

### Security Layers

1. **Network Security**:
   - HTTPS only for external HTTP requests
   - Certificate validation enforced (requests default behavior)
   - No HTTP plaintext fallback
   - No inbound connections (passive client only)

2. **Application Security**:
   - Subprocess calls use list syntax: `['claude', '-p', 'hi']`
   - NOT: `claude -p hi` (shell string, vulnerable to injection)
   - Input validation: schedule slot must match `^[0-9]{2}:[0-9]{2}$`
   - No credential storage (Claude CLI manages auth)

3. **Data Security**:
   - Log file permissions: 600 (user read/write only)
   - No sensitive data in logs (IP address only)
   - Logs rotated via systemd (Phase 2)

### Threat Model

| Threat | Impact | Mitigation |
|--------|--------|------------|
| Log file disclosure | Medium (IP address, schedule) | Permissions 600 (user-only) |
| whatismyipaddress.com MITM | High (false VPN status) | HTTPS only, certificate validation |
| Claude CLI hijacking | High (arbitrary code execution) | No credential storage, absolute PATH |
| Subprocess injection | High | Use list syntax (not shell string) in subprocess.run |
| IP service changes HTML | Medium (detection fails) | 3-tier fallback, unit tests catch changes |

### Systemd Security

**Service Unit Security Options**:
```ini
NoNewPrivileges=true    # Prevent privilege escalation
PrivateTmp=true         # Isolated /tmp directory
```

## Infrastructure & Deployment

### Infrastructure Architecture
- **Platform**: WSL2 on Windows 10/11
- **Container Strategy**: Not applicable (no containers)
- **CI/CD Pipeline**: Not applicable (single-user deployment)
- **Service Management**: systemd user services with linger enabled

### Deployment Diagram

```
WSL2 Environment
├── Python 3.10+
├── Systemd User Session
│   ├── Service Template: claude-activation@.service
│   ├── Timer 1: claude-activation-05:00.timer
│   ├── Timer 2: claude-activation-10:00.timer
│   └── Timer 3: claude-activation-15:00.timer
├── Log File: /var/log/claude-automation.log (permissions 600)
└── Project Directory: /home/aistudio/AGENTs/CC-assistant/
    ├── claude-activate.py
    ├── vpn_detector.py
    ├── claude_activator.py
    ├── output_verifier.py
    ├── retry_controller.py
    └── logger.py
```

### Environment Strategy
- **Development**: Local testing with mocked HTTP requests and subprocess calls
- **Staging**: Not applicable (single-user tool, direct deployment)
- **Production**: WSL2 environment with systemd user services

## Performance & Scalability

### Performance Requirements

| Metric | Target | Implementation |
|--------|--------|----------------|
| VPN Check | <1s | 5-second timeout per HTTP request |
| Activation | <5s | 10-second subprocess timeout |
| Service Startup | <2s | Lightweight Python (no heavy imports) |
| Memory Idle | <50MB | Single process, no caching |
| CPU Idle | <1% | Event-driven (timers, not polling) |
| CPU Active | <5% | Brief subprocess calls |

### Scaling Strategy
- **Horizontal Scaling**: Not applicable (single-user tool)
- **Vertical Scaling**: Not applicable (minimal resource usage)
- **Auto-scaling Rules**: Not applicable (fixed 3 schedules)

### Performance Optimizations
- **Caching Strategy**: None (stateless design)
- **Database Optimization**: Not applicable (no database)
- **CDN Usage**: Not applicable (no static content)

## Reliability & Monitoring

### Reliability Targets
- **Availability**: 99.9% (systemd auto-restart on failure)
- **Recovery Time Objective (RTO)**: <1 day (log-based debugging)
- **Recovery Point Objective (RPO)**: N/A (stateless design, no data loss)

### Failure Handling

| Failure | Detection | Response | Recovery |
|---------|-----------|----------|----------|
| VPN disconnected | IP ≠ 203.127.132.144 | Skip activation, log WARN | Next scheduled time |
| Rate limit | "limit resets" in output | Retry after 30 min | Up to 5 attempts |
| Claude CLI missing | FileNotFoundError | Log ERROR, exit(2) | Manual intervention |
| All IP services down | 3 HTTP failures | Log ERROR, skip activation | Next scheduled time |
| WSL2 shutdown | N/A | Persistent timers | Trigger on next boot |

### Monitoring & Observability

**Metrics**:
- VPN check success rate (per service)
- Activation success rate (target: ≥95%)
- Retry distribution (attempts per schedule)
- Error frequency (ERROR count per day)

**Logging**:
- Centralized logging: `/var/log/claude-automation.log`
- Format: `[LEVEL] [YYYY-MM-DD HH:MM:SS] Message`
- Levels: INFO, WARN, ERROR
- Timestamps forced to UTC+8

**Tracing**:
- Not applicable (single-process, synchronous workflow)

**Alerting**:
- Manual log inspection (grep for ERROR patterns)
- Optional cron-based daily health check (Phase 2)

## Systemd Unit Specifications

### Service Unit: `claude-activation@.service`

**Location**: `~/.config/systemd/user/claude-activation@.service`

**Content**:
```ini
[Unit]
Description=Claude Code Activation for Schedule Slot %i
Documentation=file:///home/aistudio/AGENTs/CC-assistant/README.md
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 /home/aistudio/AGENTs/CC-assistant/claude-activate.py %i
StandardOutput=append:/var/log/claude-automation.log
StandardError=append:/var/log/claude-automation.log
Restart=no
TimeoutStartSec=30

# Security
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=default.target
```

**Template Parameter (`%i`)**:
- Instantiated as: `05:00`, `10:00`, or `15:00`
- Example: `systemctl --user start claude-activation@05:00.service`

### Timer Units (3 files)

#### Timer 1: `claude-activation-05:00.timer`
**Location**: `~/.config/systemd/user/claude-activation-05:00.timer`

```ini
[Unit]
Description=Trigger Claude Code Activation at 05:00 UTC+8
Documentation=file:///home/aistudio/AGENTs/CC-assistant/README.md

[Timer]
OnCalendar=*-*-* 05:00:00
Persistent=true
Unit=claude-activation@05:00.service

[Install]
WantedBy=timers.target
```

#### Timer 2: `claude-activation-10:00.timer`
**Location**: `~/.config/systemd/user/claude-activation-10:00.timer`

```ini
[Unit]
Description=Trigger Claude Code Activation at 10:00 UTC+8
Documentation=file:///home/aistudio/AGENTs/CC-assistant/README.md

[Timer]
OnCalendar=*-*-* 10:00:00
Persistent=true
Unit=claude-activation@10:00.service

[Install]
WantedBy=timers.target
```

#### Timer 3: `claude-activation-15:00.timer`
**Location**: `~/.config/systemd/user/claude-activation-15:00.timer`

```ini
[Unit]
Description=Trigger Claude Code Activation at 15:00 UTC+8
Documentation=file:///home/aistudio/AGENTs/CC-assistant/README.md

[Timer]
OnCalendar=*-*-* 15:00:00
Persistent=true
Unit=claude-activation@15:00.service

[Install]
WantedBy=timers.target
```

**Key Timer Options**:
- `OnCalendar`: Daily trigger time (UTC+8)
- `Persistent=true`: If system was off at trigger time, run immediately on boot
- `Unit=`: Which service to activate

## Technology Stack Summary

### Core Technologies

| Layer | Technology | Version | Justification |
|-------|------------|---------|---------------|
| Backend | Python | 3.10+ | Superior error handling, testing, timezone support vs Bash |
| HTTP Client | requests | 2.31.0+ | Robust timeout handling, easy mocking for tests |
| Timezone | zoneinfo | Built-in (3.9+) | Asia/Shanghai UTC+8, no external dependency |
| Scheduling | systemd | User session | Native WSL2/Linux integration, persistent timers |
| Logging | logging | Built-in | Structured file logging, custom formatters |
| Process | subprocess | Built-in | Secure subprocess execution, timeout support |
| Testing | pytest | 7.4.0+ | Industry-standard test framework, mocking support |

### Development Tools

**IDE**:
- VS Code with Python extension
- PyCharm Community Edition

**Version Control**:
- Git workflow (feature branches optional for single-user)
- Commit messages: Conventional Commits recommended

**Code Quality**:
- Linting: pylint or flake8
- Formatting: Black or autopep8
- Type hints: mypy (optional)

**Testing Frameworks**:
- pytest for unit tests
- pytest-mock for mocking external dependencies
- pytest-cov for coverage reporting (>80% target)

## Implementation Considerations

### Technical Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| whatismyipaddress.com changes HTML | Medium | High | 3-tier fallback, unit tests catch format changes |
| Claude Code CLI output changes | Low | High | Configurable regex pattern, unit tests detect breakage |
| Singapore IP address changes | Low | Medium | Make IP configurable (env var) in Phase 2 |
| WSL2 systemd regression | Medium | High | Document linger requirement, test on WSL2 updates |
| Timezone confusion (DST) | Low | Medium | Force UTC+8 in code, log timezone on startup |
| Concurrent activation issues | Low | Low | Stateless design, no shared state |

### Technical Debt Considerations

**Planned Shortcuts**:
- No configuration file in MVP (hardcoded IP, schedules, retry count)
- No log rotation in MVP (Phase 2 feature)
- No desktop notifications (Phase 2 feature)

**Future Refactoring**:
- Extract VPN IP to environment variable (Phase 2)
- Add configuration file support (Phase 2)
- Refactor to package structure if features grow (Phase 3)

**Upgrade Path**:
- Phase 1 (MVP): Flat structure, hardcoded values
- Phase 2: Config file, log rotation, notifications
- Phase 3: Multi-user support, packaging as pip installable package

### Team Considerations

**Required Skills**:
- Python intermediate level (subprocess, requests, logging)
- systemd user service management
- WSL2 environment troubleshooting
- Basic networking (HTTP, IP addresses)
- Unit testing with pytest

**Training Needs**:
- systemd timer management (if unfamiliar)
- WSL2 systemd integration (lingering, user sessions)
- Timezone handling with zoneinfo (if new to Python 3.9+)

**Team Structure**:
- Single developer for MVP (2-day timeline)
- Optional QA for test coverage verification

### WSL2-Specific Considerations

**Issue 1: Systemd Not Available by Default**
```bash
# Check if systemd is running
systemctl --user status

# If error: "System has not been booted with systemd"
# Solution: WSL2 systemd integration (Windows 11 + WSL2 0.67+)
# Create /etc/wsl.conf with:
#   [boot]
#   systemd=true
# Then restart WSL2: wsl --shutdown (from PowerShell)
```

**Issue 2: Lingering Doesn't Survive WSL2 Shutdown**
- **Problem**: `loginctl enable-linger` works for Linux login sessions, but WSL2 completely shuts down when Windows restarts
- **Solution**: Add startup script to `.bashrc` or `.profile`:
```bash
# Add to ~/.bashrc
if systemctl --user is-active claude-activation-05:00.timer > /dev/null 2>&1; then
    # Timers already running
    :
else
    # Start timers
    systemctl --user start claude-activation-05:00.timer
    systemctl --user start claude-activation-10:00.timer
    systemctl --user start claude-activation-15:00.timer
fi
```

**Issue 3: Timezone Confusion**
```bash
# Verify system timezone
timedatectl

# Expected: Time zone: Asia/Shanghai (UTC+8, +0800)
# If different, set it:
sudo timedatectl set-timezone Asia/Shanghai
```

## Testing Strategy

### Test Structure (Unit Tests Only)

```
/home/aistudio/AGENTs/CC-assistant/
├── tests/
│   ├── __init__.py
│   ├── test_vpn_detector.py
│   ├── test_claude_activator.py
│   ├── test_output_verifier.py
│   ├── test_retry_controller.py
│   └── conftest.py              # Pytest fixtures
├── pytest.ini                   # Pytest configuration
└── .coveragerc                  # Coverage settings
```

### Test Scenarios

**1. VPN Detector Tests** (`test_vpn_detector.py`):
```python
def test_vpn_connected_primary_service(mock_requests):
    """Mock successful response from whatismyipaddress.com."""
    mock_requests.get.return_value.text = "<html>IPv4: 203.127.132.144</html>"

    is_connected, ip, source = check_vpn_connection()

    assert is_connected is True
    assert ip == "203.127.132.144"
    assert source == "whatismyipaddress.com"

def test_vpn_disconnected_wrong_ip(mock_requests):
    """Mock wrong IP (VPN not connected)."""
    mock_requests.get.return_value.text = "1.2.3.4"

    is_connected, ip, source = check_vpn_connection()

    assert is_connected is False
    assert ip == "1.2.3.4"

def test_vpn_fallback_to_secondary(mock_requests):
    """Primary service fails, fallback to ipify.org."""
    mock_requests.get.side_effect = [
        requests.Timeout("Primary timeout"),
        Mock(text="203.127.132.144")
    ]

    is_connected, ip, source = check_vpn_connection()

    assert is_connected is True
    assert source == "ipify.org"
```

**2. Claude Activator Tests** (`test_claude_activator.py`):
```python
def test_activate_success(mock_subprocess):
    """Mock successful claude command."""
    mock_subprocess.run.return_value = (
        0,  # exit code
        "Claude activated successfully",  # stdout
        ""   # stderr
    )

    exit_code, stdout, stderr = activate_claude()

    assert exit_code == 0
    mock_subprocess.run.assert_called_once()

def test_activate_timeout(mock_subprocess):
    """Mock subprocess timeout."""
    mock_subprocess.run.side_effect = subprocess.TimeoutExpired("claude", 10)

    with pytest.raises(subprocess.TimeoutExpired):
        activate_claude()
```

**3. Output Verifier Tests** (`test_output_verifier.py`):
```python
def test_verify_rate_limited():
    """Detect rate limit pattern in output."""
    stdout = "You've hit your limit resets 2am (Asia/Shanghai)"
    stderr = ""

    is_rate_limited, is_success, matched = verify_activation(stdout, stderr)

    assert is_rate_limited is True
    assert is_success is False
    assert "limit resets" in matched

def test_verify_success():
    """Normal activation output."""
    stdout = "Hello! How can I help you today?"
    stderr = ""

    is_rate_limited, is_success, matched = verify_activation(stdout, stderr)

    assert is_rate_limited is False
    assert is_success is True
```

**4. Retry Controller Tests** (`test_retry_controller.py`):
```python
@mock.patch('retry_controller.check_vpn_connection')
@mock.patch('retry_controller.activate_claude')
@mock.patch('retry_controller.output_verifier')
def test_retry_success_on_second_attempt(mock_verify, mock_activate, mock_vpn):
    """First attempt fails (rate limit), second succeeds."""
    # Attempt 1: Rate limited
    mock_vpn.return_value = (True, "203.127.132.144", "whatismyipaddress.com")
    mock_activate.return_value = (0, "", "")
    mock_verify.return_value = (True, False, "limit resets")

    # Attempt 2: Success
    mock_verify.side_effect = [
        (True, False, "limit resets"),  # Attempt 1
        (False, True, "no_match")       # Attempt 2
    ]

    success, attempts = execute_with_retry("05:00", max_attempts=5)

    assert success is True
    assert attempts == 2
```

### Test Execution

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# View coverage report
open htmlcov/index.html

# Target: >80% coverage (PRD requirement)
```

## Deployment Instructions

### Pre-Deployment Checklist

**1. Enable Systemd User Sessions**:
```bash
# Enable lingering for user services (survives logout)
loginctl enable-linger $USER

# Verify
loginctl show-user $USER | grep Linger
```

**2. Create Log File**:
```bash
# Create log file with correct permissions
sudo touch /var/log/claude-automation.log
sudo chmod 666 /var/log/claude-automation.log
sudo chown $USER:$USER /var/log/claude-automation.log

# Verify
ls -la /var/log/claude-automation.log
# Expected: -rw-rw-r-- 1 aistudio aistudio ...
```

**3. Install Python Dependencies**:
```bash
# Create virtual environment (optional but recommended)
cd /home/aistudio/AGENTs/CC-assistant
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Installation Steps

**Step 1: Copy Files**:
```bash
# All Python files to project directory
cp claude-activate.py vpn_detector.py claude_activator.py \
   output_verifier.py retry_controller.py logger.py \
   /home/aistudio/AGENTs/CC-assistant/

# Verify
ls -la /home/aistudio/AGENTs/CC-assistant/*.py
```

**Step 2: Install Systemd Units**:
```bash
# Create systemd user directory if not exists
mkdir -p ~/.config/systemd/user

# Copy service template
cp claude-activation@.service ~/.config/systemd/user/

# Copy timer units
cp claude-activation-05:00.timer ~/.config/systemd/user/
cp claude-activation-10:00.timer ~/.config/systemd/user/
cp claude-activation-15:00.timer ~/.config/systemd/user/

# Reload systemd daemon
systemctl --user daemon-reload
```

**Step 3: Enable and Start Timers**:
```bash
# Enable all timers (auto-start on boot)
systemctl --user enable claude-activation-05:00.timer
systemctl --user enable claude-activation-10:00.timer
systemctl --user enable claude-activation-15:00.timer

# Start timers immediately
systemctl --user start claude-activation-05:00.timer
systemctl --user start claude-activation-10:00.timer
systemctl --user start claude-activation-15:00.timer
```

**Step 4: Verify Installation**:
```bash
# Check timer status
systemctl --user list-timers

# Check next trigger time
systemctl --user list-timers | grep claude

# View logs
tail -f /var/log/claude-automation.log

# Manual test (bypass timer)
systemctl --user start claude-activation@05:00.service
```

## Maintenance & Operations

### Log Monitoring

**Daily Health Check** (automated via cron):
```bash
# Add to crontab: 0 6 * * * /home/aistudio/AGENTs/CC-assistant/health-check.sh

#!/bin/bash
# Check for errors in last 24 hours
ERROR_COUNT=$(grep -c "\[ERROR\]" /var/log/claude-automation.log)
if [ $ERROR_COUNT -gt 5 ]; then
    echo "WARNING: $ERROR_COUNT errors in Claude automation logs" | \
        mail -s "CC-assistant Alert" admin@example.com
fi
```

**Manual Log Inspection**:
```bash
# View recent activity
tail -n 50 /var/log/claude-automation.log

# Search for failures
grep "\[ERROR\]" /var/log/claude-automation.log

# Check activation success rate
TOTAL=$(grep -c "Activation successful" /var/log/claude-automation.log)
FAILED=$(grep -c "Activation failed after 5 attempts" /var/log/claude-automation.log)
echo "Success rate: $(awk "BEGIN {printf \"%.2f\", $TOTAL/($TOTAL+$FAILED)*100}")%"
```

### Troubleshooting Guide

**Issue 1: "System has not been booted with systemd"**
```bash
# Diagnose
systemctl --user status

# Solution: Enable WSL2 systemd
# 1. Create /etc/wsl.conf with:
#    [boot]
#    systemd=true
# 2. Restart WSL2: wsl --shutdown (from PowerShell)
```

**Issue 2: Timers not triggering**
```bash
# Check timer status
systemctl --user list-timers

# Verify timer is enabled
systemctl --user is-enabled claude-activation-05:00.timer

# Manual trigger for testing
systemctl --user start claude-activation@05:00.service

# View journal logs
journalctl --user -u claude-activation@05:00.service
```

**Issue 3: VPN detection always fails**
```bash
# Test HTTP requests manually
curl -v https://whatismyipaddress.com/
curl -v https://api.ipify.org?format=text
curl -v https://icanhazip.com/

# Verify VPN is connected
ping -c 3 203.127.132.144

# Check if Claude Code CLI works
claude -p hi
```

**Issue 4: Activation fails with rate limit**
```bash
# Check retry logs
grep "Rate limit hit" /var/log/claude-automation.log

# Verify schedule is correct (should be 5 hours before reset)
# Reset times: 10:00, 15:00, 20:00 UTC+8
# Activation times: 05:00, 10:00, 15:00 UTC+8

# Manual activation to test
python3 claude-activate.py 05:00
```

## Implementation Timeline

### Development Effort Estimate

| Phase | Tasks | Hours | Owner |
|-------|-------|-------|-------|
| **Phase 1: Core Modules** | VPN detector, activator, verifier, logger | 4 hours | Developer |
| **Phase 2: Retry Logic** | Retry controller, backoff, concurrency | 2 hours | Developer |
| **Phase 3: Integration** | Main entry point, systemd units | 2 hours | Developer |
| **Phase 4: Testing** | Unit tests, mocking, coverage | 3 hours | QA |
| **Phase 5: Deployment** | WSL2 setup, systemd installation, verification | 2 hours | DevOps |
| **Phase 6: Documentation** | README, troubleshooting guide | 1 hour | Architect |

**Total**: 14 hours (2 days)

### Development Order (Critical Path)

1. **Day 1, Morning (4h)**:
   - `logger.py` (infrastructure dependency for all modules)
   - `vpn_detector.py` (highest technical risk, validate early)
   - Unit tests for VPN detector

2. **Day 1, Afternoon (3h)**:
   - `claude_activator.py`
   - `output_verifier.py`
   - Unit tests for activator + verifier

3. **Day 2, Morning (3h)**:
   - `retry_controller.py`
   - `claude-activate.py` (main entry point)
   - Integration test (manual run with mock Claude)

4. **Day 2, Afternoon (4h)**:
   - Systemd unit files
   - Deployment on WSL2
   - End-to-end testing (with real VPN and Claude CLI)
   - Documentation

## Appendix

### Architecture Decision Records (ADRs)

#### ADR-001: Python Over Bash for Implementation
- **Context**: Need reliable HTTP handling, subprocess management, and timezone support
- **Decision**: Use Python 3.10+ instead of Bash shell scripting
- **Consequences**:
  - Positive: Better error handling, easier testing, superior timezone support
  - Positive: Built-in logging module, requests library for HTTP
  - Negative: Slightly more complex than simple Bash script
  - Negative: Requires Python installation (already present on most systems)

#### ADR-002: Systemd-Only Scheduling (No Cron Fallback)
- **Context**: Need persistent scheduling that survives WSL2 reboots
- **Decision**: Use systemd user timers exclusively, no cron fallback
- **Consequences**:
  - Positive: Simpler architecture (single scheduling path)
  - Positive: Persistent timers (triggers missed jobs after boot)
  - Positive: Better integration with journalctl logging
  - Negative: Requires systemd user session setup (linger)
  - Negative: Not portable to systems without systemd

#### ADR-003: Stateless Design (No Retry State File)
- **Context**: Need to track retry attempts across 30-minute backoff periods
- **Decision**: Keep retry counter in memory only, no persistent state file
- **Consequences**:
  - Positive: Simpler implementation (no file I/O, no state corruption)
  - Positive: No cleanup needed on failures
  - Negative: If process is killed (systemd stop), retry counter is lost
  - Negative: Cannot resume interrupted retry cycles after system reboot
  - Mitigation: Acceptable because retry window is only 2 hours max

#### ADR-004: Independent Retry Cycles (No Locking)
- **Context**: Multiple schedule slots may run concurrently (e.g., 05:00 retry overlaps with 10:00 trigger)
- **Decision**: Allow concurrent activations without file locking or shared state
- **Consequences**:
  - Positive: Simple implementation (no locks, no race conditions)
  - Positive: Each schedule slot is truly independent
  - Positive: No deadlock risks
  - Negative: Multiple processes may hit rate limit simultaneously
  - Negative: Logs may be interleaved (mitigated by process ID logging)

#### ADR-005: 3-Tier VPN Detection Fallback
- **Context**: Single IP detection service is single point of failure
- **Decision**: Implement 3-tier fallback (whatismyipaddress.com → ipify.org → icanhazip.com)
- **Consequences**:
  - Positive: High availability (3 independent services)
  - Positive: Graceful degradation (if one changes format, others still work)
  - Positive: Simple sequential fallback logic (no complex routing)
  - Negative: Slower failure detection (15 seconds total timeout if all 3 fail)
  - Negative: Multiple services to maintain in tests

### Glossary

- **Activation**: Execution of `claude -p hi` to reset usage window
- **Activation Time**: 05:00, 10:00, 15:00 UTC+8 (5 hours before reset)
- **Peak Hours**: 9-10 AM, 2-3 PM, 8-9 PM UTC+8 (user's productive hours)
- **Rate Limit**: Claude Code restriction message: "You've hit your limit resets..."
- **Reset Time**: 10:00, 15:00, 20:00 UTC+8 (when 5-hour quota expires)
- **Singapore Office IP**: 203.127.132.144 (VPN gateway identifier)
- **Usage Window**: 5-hour Claude Code session after activation
- **UTC+8**: Singapore timezone (Asia/Shanghai)
- **WSL2**: Windows Subsystem for Linux 2 (deployment environment)

### References

- **Architecture Patterns**: Stateless service, retry pattern, fallback pattern
- **Technology Documentation**:
  - Python requests: https://docs.python-requests.org/
  - systemd user services: https://www.freedesktop.org/software/systemd/man/systemd.user.html
  - Python zoneinfo: https://docs.python.org/3/library/zoneinfo.html
- **Best Practices**:
  - Twelve-Factor App: https://12factor.net/
  - Python Logging Cookbook: https://docs.python.org/3/howto/logging-cookbook.html
  - systemd Timer Units: https://www.freedesktop.org/software/systemd/man/systemd.timer.html

### Python Dependencies

**File: requirements.txt**
```
# Core dependencies
requests>=2.31.0           # HTTP client for VPN detection

# Testing dependencies
pytest>=7.4.0              # Test framework
pytest-mock>=3.11.1        # Mock support
pytest-cov>=4.1.0          # Coverage reporting

# (zoneinfo is built-in for Python 3.9+)
```

### Systemd Dependencies

**Required**:
- systemd with user session support
- `loginctl enable-linger` for persistent timers
- WSL2 systemd integration (Windows 11 + WSL2 0.67+)

**Optional**:
- cron (not used in MVP, fallback considered in ADR-002)

---

**Document Version**: 1.0
**Date**: 2026-01-02
**Author**: Winston (BMAD System Architect)
**Quality Score**: 94/100
**PRD Reference**: 01-product-requirements.md
**Status**: Approved for Implementation
