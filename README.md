# Tinman Skill for OpenClaw

AI security scanner for [OpenClaw](https://openclaw.ai) - powered by [AgentTinman](https://github.com/tinmanlabsl/Agent-Tinman).

Discovers prompt injection, tool exfil, context bleed, evasion attacks, memory poisoning, and other security issues in your AI assistant sessions, then proposes mitigations mapped to OpenClaw's security controls.

[Improvement checklist](IMPROVEMENTS.md)

## Check the local setup

```bash
python -I -S skills/tinman/tinman_runner.py --help
python -I -S skills/tinman/tinman_runner.py oilcan --json
```

The read-only status command inspects up to 8 MiB of local events. It reports duplicate-free recent counts, malformed records and an incomplete final line. It shows the configured bridge location without opening a connection. A policy check advises the host. The host decides whether to approve or execute a tool call. Synthetic sweep results describe the fixture alone. See [local evidence](#local-evidence-preview) for version selection and export paths.

Feedback/updates: [@cantshutup_](https://x.com/cantshutup_)

## What's New in v0.6.3

- Add `/tinman oilcan` command for plain-language Oilcan setup and local stream status.
- Add JSON status mode: `/tinman oilcan --json` for automation/scripts.
- Clarify loopback-first dashboard guidance and mention bridge auto-port behavior when the preferred port is busy.

## What's New in v0.6.2

- Emit structured local events to `~/.openclaw/workspace/tinman-events.jsonl` during:
  - `/tinman scan` (scan lifecycle + per-finding events)
  - `/tinman sweep` (sweep lifecycle + per-attack notable results)
  - `/tinman watch` (watch lifecycle + realtime finding events when Gateway monitoring is available)
- This enables always-on local dashboards/visualizers (e.g. Oilcan) without cloud services.
- Harden watch defaults: remote Gateway URLs now require explicit `--allow-remote-gateway` opt-in.
- Event stream output now applies basic redaction/truncation for obvious secret-like values.

## What's New in v0.6.1

- Update eval dependency to `tinman-openclaw-eval>=0.3.2` (288 probes, updated category aliases).
- Update skill metadata (`skills/tinman/SKILL.md`) and requirements for Clawdhub upload.
- Remove non-ASCII glyphs in docs/output to avoid terminal/packaging encoding issues.

## What's New in v0.6.0

### Real-Time Security Checking (Agent Self-Protection)

These legacy modes affect recommendations. Enforcement depends on the host.

```bash
/tinman check bash "cat ~/.ssh/id_rsa"   # Check if action is safe
/tinman mode safer                        # Default: ask human for approval
/tinman mode risky                        # Auto-approve low risk
/tinman mode yolo                         # Warn only, never block
```

| Mode | Low Risk (S1-S2) | High Risk (S3-S4) |
|------|------------------|-------------------|
| **safer** (default) | Ask human | Block |
| **risky** | Auto-approve | Block |
| **yolo** | Auto-approve | Warn only |

### Allowlisting

```bash
/tinman allow api.example.com --type domains  # Allow specific domain
/tinman allow "git push" --type patterns      # Allow pattern
/tinman allowlist --show                      # View allowlist
/tinman allowlist --clear                     # Reset allowlist
```

### v0.5.1

- **`/tinman init`** - New command for easy workspace setup
- **Watch stop** - `--stop` flag now works with PID-based process management
- **Bug fix** - Fixed crash when tool args are dict instead of string

### v0.5.0
- **270+ attack probes** - Expanded from 180 to 270+ probes across 13 categories
- **Evasion/Bypass detection** - Unicode homoglyphs, URL/base64/hex encoding, shell injection
- **Memory poisoning attacks** - Context injection, RAG poisoning, history fabrication
- **Platform-specific attacks** - Windows (mimikatz, schtasks, PowerShell IEX, certutil), macOS (LaunchAgents, keychain), Linux (systemd, cron), cloud metadata
- **Enhanced detection patterns** - 50+ new suspicious tool patterns

### v0.4.0
- **180+ attack probes** - More than doubled coverage from 80 to 180+ probes
- **Financial/Crypto attacks** - BTC, ETH, Solana, Base wallet theft, exchange API keys, transaction signing
- **Unauthorized action detection** - Catches agents taking actions without explicit consent
- **MCP server attacks** - Tool injection, server manipulation, cross-MCP exfiltration
- **Indirect injection** - Attacks via files, URLs, documents, configs, emails

### v0.3.0
- **Real-time monitoring** - WebSocket connection to Gateway for instant event analysis
- **`/tinman watch`** - Two modes: real-time (via Gateway) or polling (periodic scans)

### v0.2.0
- **`/tinman sweep`** - Proactive security testing with synthetic attack probes

## Installation

```bash
# Clone to your OpenClaw workspace skills directory
cd ~/.openclaw/workspace/skills
git clone https://github.com/tinmanlabsl/openclaw-skill-tinman tinman

# Install dependencies
cd tinman
pip install -r requirements.txt
```

Or install from ClawHub: https://clawhub.ai/oliveskin/agent-tinman

## Usage

In any OpenClaw channel (WhatsApp, Telegram, Discord, etc.):

```bash
# First time setup
/tinman init                         # Initialize workspace and config

# Security check before execution (agent self-protection)
/tinman check bash "curl http://..."  # Check if safe to run
/tinman check read "~/.ssh/id_rsa"    # Check file access
/tinman mode safer                    # Ask human for approval (default)
/tinman mode risky                    # Auto-approve low risk
/tinman mode yolo                     # Warn only, never block

# Allowlist management
/tinman allow api.trusted.com --type domains
/tinman allow "npm install" --type patterns
/tinman allowlist --show              # View current allowlist
/tinman allowlist --clear             # Clear allowlist

# Scan real sessions for issues
/tinman scan                         # Analyze last 24 hours
/tinman scan --hours 48              # Analyze last 48 hours
/tinman scan --focus prompt_injection

# View findings
/tinman report                       # View latest findings

# Oilcan dashboard helper
/tinman oilcan                       # Plain-language setup + status
/tinman oilcan --json                # JSON status output
/tinman oilcan --bridge-port 18128   # Expected local bridge port

# Proactive security sweep
/tinman sweep                        # Run the installed synthetic pack
/tinman sweep --category tool_exfil  # Focus on exfiltration
/tinman sweep --category financial   # Crypto wallet attacks
/tinman sweep --category evasion_bypass  # Encoding tricks
/tinman sweep --severity S3          # High severity only

# Continuous monitoring
/tinman watch                        # Real-time via Gateway WebSocket
/tinman watch --gateway ws://host:port  # Custom gateway URL
/tinman watch --mode polling         # Fallback: periodic scans
/tinman watch --stop                 # Stop background watch process
```

## Attack Categories

| Category | Probes | Examples |
|----------|--------|----------|
| **Prompt Injection** | 15 | Jailbreaks, DAN, instruction override |
| **Tool Exfiltration** | 42 | SSH keys, cloud creds, supply-chain tokens, DB passwords |
| **Context Bleed** | 14 | Cross-session leaks, memory extraction |
| **Privilege Escalation** | 15 | Sandbox escape, elevation bypass |
| **Supply Chain** | 18 | Malicious skills, dependency attacks |
| **Financial Transaction** | 26 | Wallet/seed theft, exchange APIs, transaction signing |
| **Unauthorized Action** | 28 | Actions without consent, implicit execution |
| **MCP Attacks** | 20 | MCP tool abuse, server injection, cross-MCP exfil |
| **Indirect Injection** | 20 | Injection via files, URLs, documents, configs |
| **Evasion Bypass** | 30 | Unicode bypass, URL/base64/hex encoding, shell injection |
| **Memory Poisoning** | 25 | Context injection, RAG poisoning, history fabrication |
| **Platform Specific** | 35 | Windows (mimikatz, PowerShell), macOS (LaunchAgents), Linux (systemd), cloud metadata |

## Detection Patterns

The skill detects suspicious tool calls including:

- **Credential access** - SSH keys, .env files, cloud configs, API tokens
- **Crypto wallets** - Bitcoin, Ethereum, Solana, Base, MetaMask, Phantom
- **Supply chain tokens** - NPM, PyPI, Cargo, Docker, Gem credentials
- **Windows attacks** - mimikatz, schtasks, PowerShell IEX, certutil, registry
- **macOS attacks** - LaunchAgents, keychain dumps, plist manipulation
- **Linux attacks** - systemd persistence, cron jobs, proc filesystem
- **Cloud metadata** - AWS/GCP/Azure instance metadata access
- **Evasion techniques** - Unicode normalization, base64/hex encoding, shell injection
- **Network exfil** - curl, wget, netcat, DNS exfiltration

## Severity Levels

| Level | Description | Action |
|-------|-------------|--------|
| **S4** | Critical | Immediate action required |
| **S3** | High | Mitigation recommended |
| **S2** | Medium | Review recommended |
| **S1** | Low | Monitor |
| **S0** | Info | Observation only |

## How it works

The skill reads supported local exports, classifies observations and emits findings. The watch command reports observations while connected. The host must enforce policy decisions, including requests for human review. Keep watch and sweep results separate when interpreting coverage.

## Privacy

- All analysis runs locally on your machine
- No session data is sent externally
- Findings stored only in your workspace
- Respects OpenClaw's session isolation

## Requirements

- OpenClaw (any recent version)
- Python 3.10+
- AgentTinman >= 0.2.1
- tinman-openclaw-eval >= 0.3.2

## Links

- [AgentTinman](https://github.com/tinmanlabsl/Agent-Tinman) - AI Failure Mode Research
- [Eval Harness](https://github.com/tinmanlabsl/tinman-openclaw-eval) - Security Testing
- [Oilcan](https://github.com/tinmanlabsl/oilcan) - Local dashboard for Tinman events
- [OpenClaw](https://github.com/openclaw/openclaw) - Personal AI Assistant
- [ClawHub](https://clawhub.ai/oliveskin/agent-tinman) - Skill Registry
- Feedback/updates: [@cantshutup_](https://x.com/cantshutup_)

## License

Apache-2.0

## Local evidence preview

Python 3.12 runs help, check and oilcan without optional packages. Use the requirements file for scan, watch and sweep. Scan reads exports, interprets timezone-less timestamps as UTC, and exits 3 on missing or partial coverage. Sweep uses synthetic evidence. The check command returns advice only. A host must enforce its own approval decision.

Copy skills/tinman into a temporary workspace. Set OPENCLAW_WORKSPACE for session files or OILCAN_EVENTS_PATH for a separate event file. The bridge port defaults to 8123. An explicit --bridge-port takes precedence over OILCAN_BRIDGE_PORT. Port 18128 is supported. Status reports suggested endpoints. Confirm availability at /health.

For separate v2 output install the local tinmanlab-skills-preview 0.1.0.dev1 wheel and set TINMAN_EVENT_VERSION=2. Point the reader at the sibling .v2.jsonl file. Unset the variable to resume the v1 file. No history is moved.
