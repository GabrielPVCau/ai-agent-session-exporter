# Security Policy

## Supported Versions

Security fixes are applied to the active `main` branch (`2.0.x`).

## Reporting a Vulnerability

Please **do not** open a public GitHub issue with details of a suspected security vulnerability.

Instead, report vulnerabilities privately via:
- **GitHub Security Advisories:** use *Report a vulnerability* under the repository's **Security** tab (when enabled), or
- **Direct contact:** reach out to the maintainer via [GitHub (@GabrielPVCau)](https://github.com/GabrielPVCau) or [LinkedIn](https://www.linkedin.com/in/gabrielcau/).

Please include:
- A clear description of the issue and affected module (e.g., `brainman/data.py`, `brainman/config.py`, `brainman/formatter.py`)
- Minimal reproduction steps (using synthetic/redacted `.jsonl` data rather than real private logs)
- Potential impact and suggested remediation, if known

You can expect an initial acknowledgment within 72 hours.

## Security & Privacy Scope Notes

- **Local-Only Execution:** BrainMan reads local session logs (`transcript.jsonl`, `transcript_full.jsonl`) and stores user preferences locally in `~/.brainman/config.json` without transmitting session data over the network.
- **Sanitization & Deletion:** Session log sanitization strips internal XML-style system tags on read, and destructive actions (such as deleting a session directory) require explicit UI confirmation.
- **No Sensitive Artifacts:** Contributors and users should never commit raw agent transcripts, API keys, or personal paths into version control.
