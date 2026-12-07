# Execution protocol
M0 Intent: extract mandatory requirements, objectives, non-goals, assumptions and acceptance tests.
M1 Feasibility: inspect actual capabilities; compare implementation routes, dependencies and licenses.
M2 Architecture: define module contracts, state, persistence and failure boundaries.
M3 Design: isolate tokens, assets, layout and interaction patterns.
M4 Core: implement and test primary utility independently.
M5 Assembly: integrate and test end-to-end experience.
M6 Verification: run checks, recover and rerun; record observed evidence.
M7 LiteLaunch: deliver executable artifact, source, startup instructions, decision ledger and reorientation map.
M8 Reorientation: after feedback, branch/checkpoint, identify affected modules, modify selectively and rerun impacted tests.

At each gate record input, artifact paths, acceptance criteria, evidence, status, dependencies, rollback and next action. Statuses: pending, passed, failed, blocked, degraded, not-run. Continue on passed gates; on failure diagnose and try a materially different feasible option. Default retry budget: two alternative attempts per blocker, adjustable to host limits. Do not mark untested gates passed. If required capability is absent, deliver the best verified partial result and identify the exact gap. Checkpoints are recoverable source snapshots where supported, not just notes.
