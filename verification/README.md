# Portable Operation Proof verification kit
Baseline RC2: 2460ca35441adb710b38d9e9967f0c33f21af815. Corrected implementation and parity tests: 2caf6857281d2be59fb808b1cb4c44e4ac35fdc6. The final candidate is the exact reviewed checkout, never a moving branch name. Clone public repository and checkout the candidate SHA supplied by maintainer; verify git rev-parse HEAD and git status --porcelain. Do not use scripts from untrusted packages. Run in isolated local environment with synthetic inputs, no credentials, external publication or paid services.
## Commands
python -m unittest discover -s tests -v
node tests/zero-proof.cjs
PYTHONPATH=. python verification/interop.py
PYTHONPATH=. python verification/browser_zero.py chromium
PYTHONPATH=. python verification/browser_zero.py firefox
PYTHONPATH=. python tests/browser_bridge.py
Record stdout/stderr and exit codes separately for each. Browser harness requires authorized Playwright/browser setup; if unavailable mark BLOCKED. The Zero harness covers representative workflows; supplement with deflate import, valid returned report, malformed archives, offline persistence, clipboard/download behavior and accessibility. Local Studio browser_bridge covers bridge only: manually exercise all remaining workflows in G04. No policy bypass.
## Independent assignments
Guardian: G02, authority, malicious inputs, malformed archive/registry/contract. Architect: G01/G03/G04/G09 and full interop; include supported platform/version. Scientist: G08, preregister and retain all runs; use benchmarks/UNIVERSAL.md. Practitioner: G06/G07, use actual bootstrap and challenge fixtures, report exact artifacts and cross-agent reorientation. Review all prior tranches and final candidate; disclose conflicts and author involvement. Submit exact commit, environment, commands, raw logs, SHA-256 of evidence, reproduction, PASS/FAIL/BLOCKED/NOT RUN, severity, remediation, independent reviewer identity. Do not self-certify independence. Use report.template.json and release/GATES.json. For each gate attach evidence paths relative to report file and digests. Run python verification/gate.py release/GATES.json verification/report.json. Exit 0 means completeness only, not authenticity or release authorization. Maintainer verifies identity and evidence separately. No merge, tag, deployment or announcement.
