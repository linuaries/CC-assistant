# Sprint Planning Document: Claude Code Usage Automation

## Executive Summary
- **Total Scope**: 79 story points
- **Estimated Duration**: 2 sprints (4 weeks)
- **Team Size Assumption**: 1 developer (single-user tool)
- **Sprint Length**: 2 weeks
- **Velocity Assumption**: 40-50 points/sprint

## Epic Breakdown

### Epic 1: Core Infrastructure & VPN Detection
**Business Value**: Enable automated VPN connectivity verification before Claude Code activations, preventing wasted attempts when disconnected from Singapore Office network.
**Total Points**: 21
**Priority**: High (critical path blocker)

#### User Stories:
1. **US-1.1: Centralized Logging Infrastructure** (5 points)
2. **US-1.2: VPN Connectivity Detection** (13 points)
3. **US-1.3: IP Verification Logic** (3 points)

### Epic 2: Claude Code Activation Engine
**Business Value**: Execute automated Claude Code activations with success verification and retry logic, ensuring 95%+ activation success rate during peak productivity hours.
**Total Points**: 34
**Priority**: High (core feature)

#### User Stories:
1. **US-2.1: Claude CLI Execution** (5 points)
2. **US-2.2: Output Verification & Rate Limit Detection** (8 points)
3. **US-2.3: Retry Controller with Backoff Logic** (13 points)
4. **US-2.4: Main Workflow Orchestration** (8 points)

### Epic 3: Systemd Integration & Deployment
**Business Value**: Deploy as persistent WSL2 service with auto-start on boot, scheduling three daily activations at 05:00, 10:00, and 15:00 UTC+8.
**Total Points**: 24
**Priority**: High (deployment requirement)

#### User Stories:
1. **US-3.1: Systemd Service Unit** (5 points)
2. **US-3.2: Systemd Timer Units** (8 points)
3. **US-3.3: WSL2 Deployment & Verification** (11 points)

## Detailed User Stories

### US-1.1: Centralized Logging Infrastructure
**Epic**: Core Infrastructure & VPN Detection
**Points**: 5
**Priority**: High

**User Story**:
As a developer automation system
I want to implement centralized structured logging with UTC+8 timestamps
So that all events can be tracked and diagnosed from a single log file

**Acceptance Criteria**:
- [ ] Create `/var/log/claude-automation.log` with permissions 600
- [ ] Implement custom formatter forcing UTC+8 timestamps (Asia/Shanghai)
- [ ] Support three log levels: INFO, WARN, ERROR
- [ ] Format: `[LEVEL] [YYYY-MM-DD HH:MM:SS] Message`
- [ ] Thread-safe logging (multiple processes may write concurrently)
- [ ] Automatic log file creation if missing

**Technical Notes**:
- Implementation approach: Python `logging` module with custom `Formatter` subclass
- Components affected: All modules depend on this infrastructure
- API endpoints: `setup_logging()`, `log_info()`, `log_warn()`, `log_error()`
- Database changes: None

**Tasks**:
1. **TSK-1.1.1**: Create logger.py module with custom SGTimeFormatter class (4h)
   - Type: Implementation
   - Dependencies: None
2. **TSK-1.1.2**: Implement log file creation with permission handling (2h)
   - Type: Implementation
   - Dependencies: TSK-1.1.1
3. **TSK-1.1.3**: Write unit tests for timezone conversion and permissions (2h)
   - Type: Testing
   - Dependencies: TSK-1.1.2
4. **TSK-1.1.4**: Code review and documentation (1h)
   - Type: Review/Documentation
   - Dependencies: TSK-1.1.3

**Definition of Done**:
- [ ] Code completed and follows PEP 8 standards
- [ ] Unit tests written and passing (>90% coverage)
- [ ] Code reviewed and approved
- [ ] Log file creation tested on WSL2
- [ ] Documentation updated (docstrings, examples)
- [ ] Acceptance criteria verified

---

### US-1.2: VPN Connectivity Detection
**Epic**: Core Infrastructure & VPN Detection
**Points**: 13
**Priority**: High

**User Story**:
As an automation script
I want to query current public IP address via 3-tier HTTP fallback
So that I can verify VPN connectivity to Singapore Office network even if primary service fails

**Acceptance Criteria**:
- [ ] Implement 3-tier fallback: whatismyipaddress.com → ipify.org → icanhazip.com
- [ ] Parse HTML response from primary service (regex IPv4 extraction)
- [ ] Handle HTTP errors (timeout, 404, 500+) gracefully with fallback
- [ ] Complete within 1 second under normal conditions (5s per request)
- [ ] Return tuple: (is_connected, detected_ip, source_service)
- [ ] Log all attempts with service name and outcome
- [ ] Compare detected IP against 203.127.132.144

**Technical Notes**:
- Implementation approach: `requests` library with sequential try/except blocks
- Components affected: `vpn_detector.py`, `logger.py`
- API endpoints: `check_vpn_connection()`
- Database changes: None

**Tasks**:
1. **TSK-1.2.1**: Implement IP service fetchers with timeout handling (4h)
   - Type: Implementation
   - Dependencies: TSK-1.1.2 (logger must exist)
2. **TSK-1.2.2**: Implement HTML regex parser for whatismyipaddress.com (3h)
   - Type: Implementation
   - Dependencies: TSK-1.2.1
3. **TSK-1.2.3**: Implement fallback logic with error logging (3h)
   - Type: Implementation
   - Dependencies: TSK-1.2.2
4. **TSK-1.2.4**: Write unit tests with mocked HTTP responses (4h)
   - Type: Testing
   - Dependencies: TSK-1.2.3
5. **TSK-1.2.5**: Manual testing with real VPN connected/disconnected (2h)
   - Type: Testing
   - Dependencies: TSK-1.2.4

**Definition of Done**:
- [ ] Code completed and follows PEP 8 standards
- [ ] Unit tests written and passing (>90% coverage)
- [ ] Code reviewed and approved
- [ ] Manual testing with VPN connected/disconnected
- [ ] Fallback behavior verified (primary service timeout → secondary)
- [ ] Documentation updated (docstrings, examples)
- [ ] Acceptance criteria verified

---

### US-1.3: IP Verification Logic
**Epic**: Core Infrastructure & VPN Detection
**Points**: 3
**Priority**: High

**User Story**:
As an automation script
I want to validate detected IP against Singapore Office network
So that I only proceed with activation when VPN is connected

**Acceptance Criteria**:
- [ ] Compare detected IPv4 against hardcoded `203.127.132.144`
- [ ] Return true if exact match, false otherwise
- [ ] Log mismatch with detected IP on failure
- [ ] Log success with IP address and source service on match
- [ ] Handle null/invalid input (return false, log warning)

**Technical Notes**:
- Implementation approach: Simple string comparison with null check
- Components affected: `vpn_detector.py` (integrated into `check_vpn_connection()`)
- API endpoints: None (part of VPN detector module)
- Database changes: None

**Tasks**:
1. **TSK-1.3.1**: Implement IP comparison logic (1h)
   - Type: Implementation
   - Dependencies: TSK-1.2.3 (VPN detector must return IP)
2. **TSK-1.3.2**: Write unit tests for match/mismatch/null cases (1h)
   - Type: Testing
   - Dependencies: TSK-1.3.1
3. **TSK-1.3.3**: Code review and documentation (1h)
   - Type: Review/Documentation
   - Dependencies: TSK-1.3.2

**Definition of Done**:
- [ ] Code completed and follows PEP 8 standards
- [ ] Unit tests written and passing (>90% coverage)
- [ ] Code reviewed and approved
- [ ] Documentation updated (docstrings, examples)
- [ ] Acceptance criteria verified

---

### US-2.1: Claude CLI Execution
**Epic**: Claude Code Activation Engine
**Points**: 5
**Priority**: High

**User Story**:
As an automation script
I want to execute Claude Code CLI activation command
So that Claude Code usage window resets to fresh 5-hour session

**Acceptance Criteria**:
- [ ] Execute: `claude -p hi` via subprocess with list syntax (no shell injection)
- [ ] Capture stdout and stderr
- [ ] Set timeout: 10 seconds
- [ ] Log execution with timestamp
- [ ] Return tuple: (exit_code, stdout, stderr)
- [ ] Handle FileNotFoundError: Log ERROR "Claude CLI not found in PATH"
- [ ] Handle subprocess.TimeoutExpired: Log ERROR "Activation timeout after 10s"

**Technical Notes**:
- Implementation approach: `subprocess.run()` with list syntax
- Components affected: `claude_activator.py`, `logger.py`
- API endpoints: `activate_claude()`
- Database changes: None

**Tasks**:
1. **TSK-2.1.1**: Implement subprocess execution with timeout (2h)
   - Type: Implementation
   - Dependencies: TSK-1.1.2 (logger)
2. **TSK-2.1.2**: Implement error handling (FileNotFoundError, TimeoutExpired) (2h)
   - Type: Implementation
   - Dependencies: TSK-2.1.1
3. **TSK-2.1.3**: Write unit tests with mocked subprocess (2h)
   - Type: Testing
   - Dependencies: TSK-2.1.2
4. **TSK-2.1.4**: Manual testing with real Claude CLI (1h)
   - Type: Testing
   - Dependencies: TSK-2.1.3

**Definition of Done**:
- [ ] Code completed and follows PEP 8 standards
- [ ] Unit tests written and passing (>90% coverage)
- [ ] Code reviewed and approved
- [ ] Manual testing with real Claude CLI
- [ ] Error handling verified (CLI missing, timeout)
- [ ] Documentation updated (docstrings, examples)
- [ ] Acceptance criteria verified

---

### US-2.2: Output Verification & Rate Limit Detection
**Epic**: Claude Code Activation Engine
**Points**: 8
**Priority**: High

**User Story**:
As an automation script
I want to parse Claude CLI output to detect rate limiting
So that I can trigger retry logic when activation fails

**Acceptance Criteria**:
- [ ] Parse stdout+stderr for pattern: "You've hit your limit resets 2am (Asia/Shanghai)"
- [ ] Return tuple: (is_rate_limited, is_success, matched_text)
- [ ] Success: Output does NOT contain failure pattern
- [ ] Failure: Output contains failure pattern (rate limit hit)
- [ ] Log verification result with timestamp
- [ ] Handle empty output (treat as success, log warning)

**Technical Notes**:
- Implementation approach: Python `re` module for regex search
- Components affected: `output_verifier.py`, `logger.py`
- API endpoints: `verify_activation(stdout, stderr)`
- Database changes: None

**Tasks**:
1. **TSK-2.2.1**: Implement regex pattern matching (2h)
   - Type: Implementation
   - Dependencies: TSK-1.1.2 (logger)
2. **TSK-2.2.2**: Implement return value logic (rate_limited, success, matched) (2h)
   - Type: Implementation
   - Dependencies: TSK-2.2.1
3. **TSK-2.2.3**: Write unit tests for rate limit/success/empty cases (3h)
   - Type: Testing
   - Dependencies: TSK-2.2.2
4. **TSK-2.2.4**: Code review and documentation (2h)
   - Type: Review/Documentation
   - Dependencies: TSK-2.2.3

**Definition of Done**:
- [ ] Code completed and follows PEP 8 standards
- [ ] Unit tests written and passing (>90% coverage)
- [ ] Code reviewed and approved
- [ ] Manual testing with real Claude CLI output
- [ ] Pattern matching verified (rate limit, success, empty)
- [ ] Documentation updated (docstrings, examples)
- [ ] Acceptance criteria verified

---

### US-2.3: Retry Controller with Backoff Logic
**Epic**: Claude Code Activation Engine
**Points**: 13
**Priority**: High

**User Story**:
As an automation script
I want to implement retry logic with 30-minute backoff up to 5 attempts
So that temporary rate limits don't cause permanent missed activations

**Acceptance Criteria**:
- [ ] Track retry count per schedule slot (max 5)
- [ ] Fixed 30-minute backoff interval (no exponential)
- [ ] On each retry: Re-check VPN → Execute activation → Verify success
- [ ] Independent retry cycles (concurrent activations allowed, no locking)
- [ ] Log retry attempts with format: `[WARN] Rate limit hit - Retry [current]/5 in 30 minutes`
- [ ] Return tuple: (final_success, attempts_made)
- [ ] Handle VPN disconnect during retry (skip attempt, don't increment counter)
- [ ] Log final outcome after 5th attempt

**Technical Notes**:
- Implementation approach: Loop with `time.sleep()` for backoff
- Components affected: `retry_controller.py`, `vpn_detector.py`, `claude_activator.py`, `output_verifier.py`
- API endpoints: `execute_with_retry(schedule_slot, max_attempts, backoff_minutes)`
- Database changes: None

**Tasks**:
1. **TSK-2.3.1**: Implement retry loop with backoff timing (4h)
   - Type: Implementation
   - Dependencies: TSK-2.1.1 (activator), TSK-2.2.1 (verifier)
2. **TSK-2.3.2**: Integrate VPN check, activation, verification in retry loop (4h)
   - Type: Implementation
   - Dependencies: TSK-2.3.1
3. **TSK-2.3.3**: Implement logging for each retry attempt (2h)
   - Type: Implementation
   - Dependencies: TSK-2.3.2
4. **TSK-2.3.4**: Write unit tests mocking all dependencies (5h)
   - Type: Testing
   - Dependencies: TSK-2.3.3
5. **TSK-2.3.5**: Integration test with real rate limit scenario (3h)
   - Type: Testing
   - Dependencies: TSK-2.3.4

**Definition of Done**:
- [ ] Code completed and follows PEP 8 standards
- [ ] Unit tests written and passing (>90% coverage)
- [ ] Code reviewed and approved
- [ ] Integration test with real Claude CLI rate limit
- [ ] Retry timing verified (30-minute intervals)
- [ ] Concurrent retry behavior tested (parallel processes)
- [ ] Documentation updated (docstrings, examples)
- [ ] Acceptance criteria verified

---

### US-2.4: Main Workflow Orchestration
**Epic**: Claude Code Activation Engine
**Points**: 8
**Priority**: High

**User Story**:
As an automation script
I want to implement main entry point coordinating all modules
So that systemd timers can trigger activations with proper exit codes

**Acceptance Criteria**:
- [ ] Parse command line argument (schedule slot: 05:00/10:00/15:00)
- [ ] Initialize logging on startup
- [ ] Call execute_with_retry() with correct parameters
- [ ] Return exit code: 0 (success), 1 (VPN failure), 2 (activation failed)
- [ ] Log startup with schedule slot and timestamp
- [ ] Validate input (must match pattern ^[0-9]{2}:[0-9]{2}$)
- [ ] Handle unexpected errors with try/except and log ERROR

**Technical Notes**:
- Implementation approach: `argparse` for CLI parsing, orchestration logic
- Components affected: `claude-activate.py`, all modules
- API endpoints: `main(schedule_slot)`
- Database changes: None

**Tasks**:
1. **TSK-2.4.1**: Implement CLI argument parsing and validation (2h)
   - Type: Implementation
   - Dependencies: TSK-1.1.2 (logger)
2. **TSK-2.4.2**: Implement workflow orchestration (VPN → Retry → Exit code) (3h)
   - Type: Implementation
   - Dependencies: TSK-2.3.3 (retry controller)
3. **TSK-2.4.3**: Write unit tests with mocked dependencies (2h)
   - Type: Testing
   - Dependencies: TSK-2.4.2
4. **TSK-2.4.4**: Integration test with systemd timer (1h)
   - Type: Testing
   - Dependencies: TSK-2.4.3
5. **TSK-2.4.5**: Code review and documentation (1h)
   - Type: Review/Documentation
   - Dependencies: TSK-2.4.4

**Definition of Done**:
- [ ] Code completed and follows PEP 8 standards
- [ ] Unit tests written and passing (>90% coverage)
- [ ] Code reviewed and approved
- [ ] Integration test with real systemd timer
- [ ] Exit codes verified (0/1/2)
- [ ] Documentation updated (docstrings, usage examples)
- [ ] Acceptance criteria verified

---

### US-3.1: Systemd Service Unit
**Epic**: Systemd Integration & Deployment
**Points**: 5
**Priority**: High

**User Story**:
As a system administrator
I want to create systemd user service template
So that activations can be triggered by timers for any schedule slot

**Acceptance Criteria**:
- [ ] Service unit: `~/.config/systemd/user/claude-activation@.service`
- [ ] Type: `oneshot` (not daemon, runs once per trigger)
- [ ] Template parameter `%i` accepts schedule slot (05:00/10:00/15:00)
- [ ] ExecStart: `/usr/bin/python3 /home/aistudio/AGENTs/CC-assistant/claude-activate.py %i`
- [ ] Standard output/error: Append to `/var/log/claude-automation.log`
- [ ] Restart: no (handled by retry logic in code)
- [ ] Security options: NoNewPrivileges=true, PrivateTmp=true

**Technical Notes**:
- Implementation approach: Create `.service` template file
- Components affected: Systemd configuration
- API endpoints: None (systemd unit)
- Database changes: None

**Tasks**:
1. **TSK-3.1.1**: Create service unit template file (2h)
   - Type: Implementation
   - Dependencies: TSK-2.4.2 (main workflow must exist)
2. **TSK-3.1.2**: Configure security options and logging (1h)
   - Type: Implementation
   - Dependencies: TSK-3.1.1
3. **TSK-3.1.3**: Manual testing with systemctl --user start (1h)
   - Type: Testing
   - Dependencies: TSK-3.1.2
4. **TSK-3.1.4**: Code review and documentation (1h)
   - Type: Review/Documentation
   - Dependencies: TSK-3.1.3

**Definition of Done**:
- [ ] Service unit file created
- [ ] Template parameter tested with all 3 schedule slots
- [ ] Security options configured
- [ ] Logging verified in /var/log/claude-automation.log
- [ ] Documentation updated (systemd setup, usage examples)
- [ ] Acceptance criteria verified

---

### US-3.2: Systemd Timer Units
**Epic**: Systemd Integration & Deployment
**Points**: 8
**Priority**: High

**User Story**:
As a system administrator
I want to create three systemd timer units
So that activations trigger at precise times daily (05:00, 10:00, 15:00 UTC+8)

**Acceptance Criteria**:
- [ ] Three timer units:
  - `claude-activation-05:00.timer` → `OnCalendar=*-*-* 05:00:00`
  - `claude-activation-10:00.timer` → `OnCalendar=*-*-* 10:00:00`
  - `claude-activation-15:00.timer` → `OnCalendar=*-*-* 15:00:00`
- [ ] Persistent: true (trigger if missed during downtime)
- [ ] Unit= points to `claude-activation@%i.service` template
- [ ] Description documents trigger time and purpose
- [ ] All timers enable with `systemctl --user enable *.timer`

**Technical Notes**:
- Implementation approach: Create three `.timer` files
- Components affected: Systemd configuration
- API endpoints: None (systemd units)
- Database changes: None

**Tasks**:
1. **TSK-3.2.1**: Create timer unit for 05:00 schedule (2h)
   - Type: Implementation
   - Dependencies: TSK-3.1.2 (service unit must exist)
2. **TSK-3.2.2**: Create timer units for 10:00 and 15:00 schedules (2h)
   - Type: Implementation
   - Dependencies: TSK-3.2.1
3. **TSK-3.2.3**: Test timer listing and next trigger time (2h)
   - Type: Testing
   - Dependencies: TSK-3.2.2
4. **TSK-3.2.4**: Code review and documentation (2h)
   - Type: Review/Documentation
   - Dependencies: TSK-3.2.3

**Definition of Done**:
- [ ] Three timer units created
- [ ] OnCalendar times verified for all schedules
- [ ] Persistent option enabled
- [ ] systemctl --user list-timers shows all timers
- [ ] Next trigger time verified
- [ ] Documentation updated (timer management, usage examples)
- [ ] Acceptance criteria verified

---

### US-3.3: WSL2 Deployment & Verification
**Epic**: Systemd Integration & Deployment
**Points**: 11
**Priority**: High

**User Story**:
As a system administrator
I want to deploy automation as systemd user service on WSL2
So that it auto-starts on WSL2 boot and triggers activations at scheduled times

**Acceptance Criteria**:
- [ ] Enable systemd user session in WSL2 (create /etc/wsl.conf)
- [ ] Enable lingering for user services (loginctl enable-linger)
- [ ] Create log file with correct permissions (666)
- [ ] Install service template and timer units to ~/.config/systemd/user/
- [ ] Enable and start all three timers (05:00, 10:00, 15:00)
- [ ] Verify timer status with systemctl --user list-timers
- [ ] Test manual trigger: systemctl --user start claude-activation@05:00.service
- [ ] Verify logs in /var/log/claude-automation.log
- [ ] Add startup script to .bashrc for timer auto-start on WSL2 boot

**Technical Notes**:
- Implementation approach: Bash deployment script
- Components affected: All modules, systemd units
- API endpoints: None (deployment task)
- Database changes: None

**Tasks**:
1. **TSK-3.3.1**: Create deployment checklist document (2h)
   - Type: Documentation
   - Dependencies: TSK-3.1.1, TSK-3.2.2 (systemd units must exist)
2. **TSK-3.3.2**: Enable WSL2 systemd integration (1h)
   - Type: Implementation
   - Dependencies: TSK-3.3.1
3. **TSK-3.3.3**: Create log file and set permissions (1h)
   - Type: Implementation
   - Dependencies: TSK-3.3.2
4. **TSK-3.3.4**: Install systemd units and enable timers (2h)
   - Type: Implementation
   - Dependencies: TSK-3.3.3
5. **TSK-3.3.5**: Add startup script to .bashrc (1h)
   - Type: Implementation
   - Dependencies: TSK-3.3.4
6. **TSK-3.3.6**: End-to-end testing (manual trigger + timer verification) (3h)
   - Type: Testing
   - Dependencies: TSK-3.3.5
7. **TSK-3.3.7**: Update README with deployment instructions (2h)
   - Type: Documentation
   - Dependencies: TSK-3.3.6

**Definition of Done**:
- [ ] WSL2 systemd enabled and verified
- [ ] Lingering enabled and verified
- [ ] Log file created with correct permissions
- [ ] All three timers installed and enabled
- [ ] Manual trigger tested successfully
- [ ] Timer next trigger time verified
- [ ] Startup script added to .bashrc
- [ ] README updated with deployment steps
- [ ] Acceptance criteria verified

---

## Sprint Plan

### Sprint 1 (Weeks 1-2)
**Sprint Goal**: Build core infrastructure, VPN detection, and activation engine with full test coverage
**Planned Velocity**: 42 points

#### Committed Stories:
| Story ID | Title | Points | Priority |
|----------|-------|--------|----------|
| US-1.1 | Centralized Logging Infrastructure | 5 | High |
| US-1.2 | VPN Connectivity Detection | 13 | High |
| US-1.3 | IP Verification Logic | 3 | High |
| US-2.1 | Claude CLI Execution | 5 | High |
| US-2.2 | Output Verification & Rate Limit Detection | 8 | High |
| US-2.3 | Retry Controller with Backoff Logic | 13 | High |

#### Key Deliverables:
- Centralized logging infrastructure with UTC+8 timestamps
- VPN detection with 3-tier HTTP fallback
- Claude CLI execution module
- Output verification with rate limit detection
- Retry controller with 30-minute backoff
- 90%+ test coverage for all modules

#### Dependencies:
- Python 3.10+ installed on WSL2
- requests library available
- Claude Code CLI in PATH

#### Risks:
- **Risk**: whatismyipaddress.com HTML format changes break parser
  - **Mitigation**: 3-tier fallback provides redundancy, unit tests catch changes early
- **Risk**: VPN detection timeout exceeds 1 second target
  - **Mitigation**: 5-second timeout per request is acceptable, documented in NFRs

---

### Sprint 2 (Weeks 3-4)
**Sprint Goal**: Complete workflow orchestration, systemd integration, and WSL2 deployment
**Planned Velocity**: 37 points

#### Committed Stories:
| Story ID | Title | Points | Priority |
|----------|-------|--------|----------|
| US-2.4 | Main Workflow Orchestration | 8 | High |
| US-3.1 | Systemd Service Unit | 5 | High |
| US-3.2 | Systemd Timer Units | 8 | High |
| US-3.3 | WSL2 Deployment & Verification | 11 | High |
| US-3.4 | Documentation & README | 5 | Medium |

#### Key Deliverables:
- Main entry point with CLI parsing and exit codes
- Systemd service template unit
- Three systemd timer units (05:00, 10:00, 15:00)
- WSL2 deployment with lingering enabled
- Complete README with setup and troubleshooting

#### Dependencies:
- Sprint 1 completion (all modules must exist)
- systemd user session enabled in WSL2
- Claude Code CLI functional

#### Risks:
- **Risk**: WSL2 systemd not available by default (older WSL2 versions)
  - **Mitigation**: Document WSL2 0.67+ requirement and /etc/wsl.conf setup
- **Risk**: Lingering doesn't survive WSL2 shutdown
  - **Mitigation**: Add startup script to .bashrc for timer auto-start

---

## Critical Path

### Sequence of Critical Tasks:
1. **US-1.1** (Logging Infrastructure) →
2. **US-1.2** (VPN Detection) →
3. **US-2.1** (Claude CLI Execution) →
4. **US-2.2** (Output Verification) →
5. **US-2.3** (Retry Controller) →
6. **US-2.4** (Main Workflow) →
7. **US-3.1** (Systemd Service) →
8. **US-3.2** (Systemd Timers) →
9. **US-3.3** (WSL2 Deployment)

### Potential Bottlenecks:
- **Bottleneck 1**: VPN Detection (US-1.2) is highest technical risk due to HTML parsing
  - **Mitigation**: Front-load in Sprint 1, implement fallback early, validate with real testing
- **Bottleneck 2**: Retry Logic (US-2.3) has complex integration points
  - **Mitigation**: Thorough mocking in unit tests, integration testing before deployment
- **Bottleneck 3**: WSL2 Deployment (US-3.3) depends on systemd availability
  - **Mitigation**: Verify WSL2 version early, document setup clearly in README

---

## Risk Register

| Risk | Probability | Impact | Mitigation Strategy | Owner |
|------|------------|--------|-------------------|--------|
| whatismyipaddress.com HTML format changes | Medium | High | 3-tier fallback, unit tests catch changes early | Developer |
| Claude Code CLI output format changes | Low | High | Configurable regex pattern, unit tests detect breakage | Developer |
| Singapore IP address changes (203.127.132.144) | Low | Medium | Hardcoded in MVP, make configurable in Phase 2 | Product Owner |
| WSL2 systemd regression (older versions) | Medium | High | Document WSL2 0.67+ requirement, provide /etc/wsl.conf setup | Developer |
| Timezone confusion (DST, system timezone) | Low | Medium | Force UTC+8 in code with zoneinfo, log timezone on startup | Developer |
| Rate limit window exceeds 2 hours (5 retries × 30 min) | Medium | Low | Acceptable for MVP, documented in retry timeline | Product Owner |
| Concurrent retry processes hit rate limit simultaneously | Low | Low | Stateless design allows concurrency, documented in ADR-004 | Developer |
| Log file grows unbounded (no rotation in MVP) | Low | Low | Manual log cleanup documented, Phase 2 feature | Developer |

---

## Dependencies

### Internal Dependencies:
- **US-1.2 (VPN Detection)** depends on US-1.1 (Logging Infrastructure)
- **US-2.3 (Retry Controller)** depends on US-2.1, US-2.2, US-1.2
- **US-2.4 (Main Workflow)** depends on US-2.3 (Retry Controller)
- **US-3.3 (WSL2 Deployment)** depends on US-3.1, US-3.2 (Systemd units)

### External Dependencies:
- **Claude Code CLI**: Must be installed and functional in PATH
- **Cisco AnyConnect VPN**: User-managed, script detects connectivity passively
- **whatismyipaddress.com**: Primary IP detection service (has fallbacks)
- **systemd user session**: Must be enabled in WSL2 (requires WSL2 0.67+)
- **Python 3.10+**: Required for zoneinfo (built-in timezone support)

### Deployment Dependencies:
1. Enable WSL2 systemd (create /etc/wsl.conf)
2. Restart WSL2 (wsl --shutdown from PowerShell)
3. Enable lingering (loginctl enable-linger $USER)
4. Create log file (/var/log/claude-automation.log)
5. Install Python dependencies (pip install -r requirements.txt)

---

## Technical Debt Allocation

### Planned Technical Debt:
- **Sprint 1**: None (all critical path features)
- **Sprint 2**: Hardcoded IP address (203.127.132.144) - make configurable in Phase 2 (3 points)
- **Sprint 2**: No log rotation (accept for MVP, Phase 2 feature) (5 points)
- **Sprint 2**: No configuration file (hardcoded schedules, retry count) (8 points)

**Total Technical Debt**: 16 points (Phase 2 backlog)

---

## Testing Strategy

### Test Coverage by Sprint:
- **Sprint 1**: Unit tests for all modules (logger, vpn_detector, claude_activator, output_verifier, retry_controller)
  - Target: >90% coverage
  - Tools: pytest, pytest-mock, pytest-cov
- **Sprint 2**: Integration tests (main workflow, systemd timers)
  - Manual testing with real Claude CLI
  - End-to-end deployment testing on WSL2

### Test Automation Plan:
- CI/CD pipeline: Not applicable (single-user tool, manual deployment)
- Automated test suite: pytest via make test or GitHub Actions (optional for Phase 2)
- Pre-commit hooks: Local pytest run before commits (recommended)

### Test Scenarios:
- **Happy Path**: VPN connected → Activation succeeds → Return exit code 0
- **VPN Disconnected**: VPN not connected → Skip activation → Return exit code 1
- **Rate Limit Retry**: First attempt fails (rate limit) → Retry 4 more times → Success on attempt 5
- **All Services Down**: All 3 IP services fail → Log ERROR → Skip activation
- **Claude CLI Missing**: FileNotFoundError → Log ERROR → Return exit code 2
- **Concurrent Activations**: Two schedule slots retry simultaneously → No conflicts

---

## Resource Requirements

### Development Team:
- Backend Developers: 1 (Python + systemd)
- Frontend Developers: 0 (CLI-only tool)
- Full-stack Developers: 0
- **Total**: 1 developer

### Support Requirements:
- DevOps: Low (deployment is straightforward systemd setup)
- QA: Low (unit tests automated, manual testing for integration)
- UX/UI: None (CLI-only, no GUI)
- Documentation: Medium (README, troubleshooting guide, systemd setup)

### External Resources:
- WSL2 environment with Windows 11 host
- Claude Code Pro subscription (for testing)
- Cisco AnyConnect VPN access (for testing)

---

## Success Metrics

### Sprint Success Criteria:
- Sprint goal achievement rate: >90% (all critical stories completed)
- Velocity consistency: ±10% (target 40-50 points, actual 36-55 acceptable)
- Bug escape rate: <5% (post-deployment bugs <1 per sprint)
- Technical debt ratio: <20% (16 points debt / 79 total = 20%, acceptable for MVP)

### Feature Success Criteria:
- **Primary Metric**: 0 interruptions during peak productivity hours (9-10 AM, 2-3 PM, 8-9 PM)
- Activation Success Rate: ≥95% successful activations when VPN is connected
- Reliability: ≤1 missed activation per month due to script failures
- Performance: VPN check <1s, activation <5s, service startup <2s
- Test Coverage: >90% for all modules
- Documentation: Complete README with deployment and troubleshooting

---

## Recommendations

### For Product Owner:
1. **Monitor First Week**: After Sprint 2 deployment, review logs daily for first week to identify edge cases
2. **Plan Phase 2**: Begin planning for configuration file support (IP address, schedules, retry count)
3. **Track Metrics**: Measure activation success rate and missed activations to validate ROI

### For Development Team:
1. **Front-load VPN Detection**: Implement and test US-1.2 (VPN Detection) first in Sprint 1, as it's the highest technical risk
2. **Test Real Claude CLI Early**: Don't rely solely on mocked subprocess calls. Test with real Claude CLI in Sprint 1
3. **Document WSL2 Setup**: Create detailed WSL2 systemd setup guide in Sprint 2, as this is the most common deployment friction point

### For Stakeholders:
1. **Verify WSL2 Version**: Ensure WSL2 version is 0.67+ (Windows 11) before Sprint 2 deployment starts
2. **Test VPN Connectivity**: Verify Cisco AnyConnect VPN connects successfully and assigns IP 203.127.132.144
3. **Monitor Logs**: After deployment, check logs weekly to ensure system is operating correctly

---

## User Confirmation Summary

### Clarified Requirements:
1. **IP Address Configuration**: Hardcoded in MVP (203.127.132.144), configurable in Phase 2 ✓
2. **Retry Count**: 5 attempts (2-hour retry window) ✓
3. **Log Rotation**: Manual cleanup acceptable, defer to Phase 2 ✓
4. **Desktop Notifications**: Defer to Phase 2 ✓

### Approved Assumptions:
- Single developer working full-time
- WSL2 on Windows 11 with systemd support (0.67+)
- Claude Code CLI output format is stable
- VPN assigns IP 203.127.132.144 consistently
- No CI/CD pipeline (manual deployment)
- System timezone Asia/Shanghai (UTC+8), forced in code
- Concurrent activations allowed (stateless design)

---

## Appendix

### Estimation Guidelines Used:
- **1 point**: Trivial change, <2 hours (e.g., US-1.3: IP verification logic)
- **3 points**: Moderate complexity (e.g., US-3.1: Systemd service unit)
- **5 points**: Simple feature, well understood (e.g., US-1.1: Logging infrastructure, US-2.1: CLI execution)
- **8 points**: Complex feature, integration effort (e.g., US-2.2: Output verification, US-3.2: Timer units, US-2.4: Main workflow)
- **13 points**: Very complex, significant unknowns (e.g., US-1.2: VPN detection with HTTP fallback, US-2.3: Retry logic)

### Velocity Assumptions:
- Based on: Single developer, Python expertise, systemd familiarity
- Factors considered: Learning curve (low for Python, medium for WSL2 systemd), technical complexity (medium for VPN detection)
- Target: 40-50 points per 2-week sprint (industry standard for 1 developer)

### Agile Ceremonies Schedule:
- Daily Standup: Not applicable (single developer)
- Sprint Planning: 2 hours per sprint (self-planning)
- Sprint Review: 1 hour per sprint (self-review with PO)
- Sprint Retrospective: 30 minutes per sprint (self-reflection)
- Backlog Refinement: 1 hour per sprint (plan next sprint)

### Fibonacci Sequence Used:
1, 2, 3, 5, 8, 13, 21
- Stories larger than 13 points should be broken down further
- No 21-point stories in this plan (all decomposed to ≤13)

---

**Document Version**: 1.0 (Final)
**Date**: 2026-01-02
**Author**: BMAD Scrum Master (Automated)
**Based on**:
  - PRD v1.0 (Quality Score: 92/100)
  - Architecture v1.0 (Quality Score: 94/100)
**Status**: Approved for Implementation

---

## Sprint Status Update (Post-Review)

**Date**: 2026-01-02
**Reviewer**: BMAD Review Agent (Independent)
**Review Document**: 04-dev-reviewed.md

### Sprint 1 Status: ✅ COMPLETE

**Actual Velocity**: 47 points (within 40-50 target)

**Stories Completed**: 6/6 (100%)
- ✅ US-1.1: Centralized Logging Infrastructure (5 points) - COMPLETE
- ✅ US-1.2: VPN Connectivity Detection (13 points) - COMPLETE
- ✅ US-1.3: IP Verification Logic (3 points) - COMPLETE
- ✅ US-2.1: Claude CLI Execution (5 points) - COMPLETE
- ✅ US-2.2: Output Verification & Rate Limit Detection (8 points) - COMPLETE
- ✅ US-2.3: Retry Controller with Backoff Logic (13 points) - COMPLETE

**Quality Metrics**:
- Test Coverage: 93.60% ✅ (exceeds 90% threshold)
- All Tests Passing: 22/22 ✅
- Code Quality: Excellent ✅
- Security: Excellent (10/10) ✅

### Sprint 2 Status: ⚠️ PARTIALLY COMPLETE - CRITICAL ISSUES FOUND

**Actual Velocity**: 32 points (below 37 target due to CRITICAL issues)

**Stories Completed**: 4/5 (80%)
- ✅ US-2.4: Main Workflow Orchestration (8 points) - COMPLETE
- ⚠️ US-3.1: Systemd Service Unit (5 points) - COMPLETE WITH CRITICAL ISSUE
- ❌ US-3.2: Systemd Timer Units (8 points) - COMPLETE WITH 4 CRITICAL ISSUES
- ✅ US-3.3: WSL2 Deployment & Verification (11 points) - COMPLETE
- ℹ️ US-3.4: Documentation & README (5 points) - MOSTLY COMPLETE

**Review Findings**:
- **CRITICAL Issues**: 5 found (all in systemd timer configuration)
- **MAJOR Issues**: 6 found (testing gaps, documentation)
- **MINOR Issues**: 2 found (style inconsistencies)

### Sprint 3: CRITICAL FIXES & QA HANDOFF (NEW)

**Sprint Goal**: Fix all CRITICAL and high-priority MAJOR issues, prepare for QA handoff

**Duration**: 1-2 days (accelerated timeline)
**Velocity Target**: 13 points

#### User Stories:

**US-3.5: Fix Systemd Timer Configuration** (3 points) - CRITICAL
**Priority**: 🔴 CRITICAL (Blocker for QA)

**Acceptance Criteria**:
- [ ] Fix CRITICAL-1: Change Documentation URL in service unit to local README path
- [ ] Fix CRITICAL-2: Update `Unit=` in `claude-activation-05:00.timer` to `claude-activation@05:00.service`
- [ ] Fix CRITICAL-3: Update `Unit=` in `claude-activation-10:00.timer` to `claude-activation@10:00.service`
- [ ] Fix CRITICAL-4: Update `Unit=` in `claude-activation-15:00.timer` to `claude-activation@15:00.service`
- [ ] Reload systemd daemon: `systemctl --user daemon-reload`
- [ ] Verify timers: `systemctl --user list-timers` shows all three timers with correct unit names
- [ ] Manual trigger test: `systemctl --user start claude-activation@05:00.service` succeeds

**Technical Notes**:
- Issue: Template parameter `%i` is invalid in timer `Unit=` directive
- Fix: Hardcode actual service instance names in each timer
- Files affected: All three `*.timer` files and `*.service` file
- Estimated time: 30 minutes

**Tasks**:
1. **TSK-3.5.1**: Fix service unit Documentation URL (5min)
2. **TSK-3.5.2**: Fix Unit= directive in all three timers (10min)
3. **TSK-3.5.3**: Reload systemd and verify timers (10min)
4. **TSK-3.5.4**: Document fix in changelog (5min)

**Definition of Done**:
- [ ] All 5 CRITICAL issues resolved
- [ ] Timer configuration verified via `systemctl --user list-timers`
- [ ] Manual trigger succeeds for all three schedule slots
- [ ] Architecture compliance restored

---

**US-3.6: Add Missing Test Coverage** (5 points) - HIGH PRIORITY
**Priority**: 🟠 MAJOR (Testing gap)

**Acceptance Criteria**:
- [ ] Add integration test (MAJOR-3): Test full workflow with minimal mocking
- [ ] Add concurrent retry test (MAJOR-4): Spawn two processes with different schedule slots
- [ ] Cover vpn_detector.py lines 57-58 (MAJOR-5): Test malformed HTML response
- [ ] Cover retry_controller.py line 62 (MAJOR-6): Test exhausted retry path
- [ ] Achieve 95%+ coverage (up from 93.60%)
- [ ] All new tests passing

**Technical Notes**:
- Integration test should mock only external dependencies (requests, subprocess)
- Concurrent test should use multiprocessing or subprocess to spawn parallel activations
- Malformed HTML test should return None from `_parse_html_ip()`
- Exhausted retry test should trigger all 5 retries and verify final return

**Tasks**:
1. **TSK-3.6.1**: Add integration test to test_claude_activate.py (2h)
2. **TSK-3.6.2**: Add concurrent retry test to test_retry_controller.py (1.5h)
3. **TSK-3.6.3**: Add malformed HTML test to test_vpn_detector.py (30min)
4. **TSK-3.6.4**: Add exhausted retry test to test_retry_controller.py (30min)
5. **TSK-3.6.5**: Verify coverage >= 95% (30min)

**Definition of Done**:
- [ ] All 4 MAJOR testing issues resolved
- [ ] Coverage >= 95%
- [ ] All tests passing (target: 26+ tests)
- [ ] Test suite completes in <5 seconds

---

**US-3.7: Complete Documentation** (2 points) - MEDIUM PRIORITY
**Priority**: 🟡 MAJOR (Documentation gap)

**Acceptance Criteria**:
- [ ] Add `journalctl --user -u claude-activation -f` command to README (MAJOR-1)
- [ ] Fix retry_controller docstring to document `attempts_made` return value (MAJOR-2)
- [ ] Verify all commands in README work on WSL2
- [ ] Add systemd troubleshooting section to README

**Technical Notes**:
- Journal command should go in "Troubleshooting" section
- Docstring should explain: 0 = VPN disconnected, 1-5 = actual attempts made
- Verification requires WSL2 environment with systemd

**Tasks**:
1. **TSK-3.7.1**: Update README with journalctl command (30min)
2. **TSK-3.7.2**: Update retry_controller docstring (15min)
3. **TSK-3.7.3**: Verify all README commands (30min)
4. **TSK-3.7.4**: Code review (15min)

**Definition of Done**:
- [ ] README complete with all debugging commands
- [ ] All docstrings accurate and helpful
- [ ] All commands verified on WSL2
- [ ] Documentation ready for QA

---

**US-3.8: QA Handoff Preparation** (3 points) - HIGH PRIORITY
**Priority**: 🟠 MAJOR (Release blocker)

**Acceptance Criteria**:
- [ ] Run full test suite: `pytest -v --cov=. --cov-report=html`
- [ ] Verify coverage >= 95%
- [ ] Manual deployment testing on WSL2
- [ ] Verify all three timers trigger correctly
- [ ] Verify log file creation and permissions
- [ ] Create QA test plan document
- [ ] Tag release: `v1.0.0-rc1` (release candidate 1)

**Technical Notes**:
- Manual testing should cover: happy path, VPN disconnect, rate limit retry
- Timer verification requires waiting for scheduled time or manual triggering
- QA test plan should include scenarios from review document section 6

**Tasks**:
1. **TSK-3.8.1**: Run full test suite and verify coverage (30min)
2. **TSK-3.8.2**: Manual deployment on clean WSL2 instance (1h)
3. **TSK-3.8.3**: End-to-end testing (all scenarios) (1h)
4. **TSK-3.8.4**: Create QA test plan document (30min)
5. **TSK-3.8.5**: Tag release candidate (15min)

**Definition of Done**:
- [ ] All tests passing with 95%+ coverage
- [ ] Manual testing complete, all scenarios verified
- [ ] QA test plan document ready
- [ ] Release candidate tagged
- [ ] Ready for QA handoff

---

### Updated Sprint Timeline

**Original Plan**: 2 sprints (4 weeks)
**Actual Timeline**: 3 sprints (4 weeks + 2 days)

**Sprint 3 Schedule**:
- **Day 1 (Morning)**: Fix CRITICAL issues (US-3.5) - 3 hours
- **Day 1 (Afternoon)**: Add missing tests (US-3.6) - 4 hours
- **Day 2 (Morning)**: Complete documentation (US-3.7) - 2 hours
- **Day 2 (Afternoon)**: QA handoff prep (US-3.8) - 2.5 hours
- **Day 3**: Buffer for unexpected issues, re-review

**Total Sprint 3 Effort**: 11.5 hours (~1.5 days)

### Updated Risk Register

**New Risks Added in Review**:

| Risk | Probability | Impact | Mitigation Strategy | Owner |
|------|------------|--------|-------------------|--------|
| **Systemd timer configuration broken** | **High** | **Critical** | Fix CRITICAL-2,3,4,5 immediately (US-3.5) | Developer |
| Integration bugs escape to production | Medium | High | Add integration test (US-3.6.1) | Developer |
| Concurrent retry behavior unvalidated | Low | Medium | Add concurrent process test (US-3.6.2) | Developer |
| QA unable to debug systemd issues | Low | Medium | Document journalctl command (US-3.7.1) | Developer |

### Updated Success Metrics

**Sprint 3 Success Criteria**:
- All CRITICAL issues resolved (5/5) ✅
- All high-priority MAJOR issues resolved (4/6) ✅
- Coverage >= 95% ✅
- Manual testing complete ✅
- QA handoff ready ✅

**Feature Success Criteria** (Unchanged):
- Primary Metric: 0 interruptions during peak productivity hours
- Activation Success Rate: ≥95% successful activations when VPN is connected
- Reliability: ≤1 missed activation per month due to script failures
- Performance: VPN check <1s, activation <5s, service startup <2s
- Test Coverage: >90% for all modules (NOW: >=95%)
- Documentation: Complete README with deployment and troubleshooting

### Recommendations for Development Team

**Immediate Actions** (Today):
1. Fix CRITICAL-1 through CRITICAL-5 (systemd timer configuration)
2. Verify timers with `systemctl --user list-timers`
3. Test manual trigger for all three schedule slots

**Next Actions** (Tomorrow):
4. Add integration test (MAJOR-3)
5. Add concurrent retry test (MAJOR-4)
6. Cover missing test lines (MAJOR-5, MAJOR-6)

**Final Actions** (Day 2-3):
7. Update README and docstrings
8. Manual deployment testing
9. QA handoff preparation

### Release Readiness Checklist

**Before QA Handoff**:
- [ ] All 5 CRITICAL issues fixed
- [ ] At least 4 of 6 MAJOR issues fixed
- [ ] Coverage >= 95%
- [ ] Manual testing complete
- [ ] QA test plan document ready
- [ ] Release candidate tagged
- [ ] Re-review scheduled

**After QA Approval**:
- [ ] Tag final release: `v1.0.0`
- [ ] Deploy to production (WSL2)
- [ ] Monitor first week logs daily
- [ ] Document production metrics

---

**Document Version**: 1.1 (Updated after code review)
**Last Updated**: 2026-01-02
**Status**: Sprint 3 added, CRITICAL issues identified
**Next Review**: After Sprint 3 fixes complete
