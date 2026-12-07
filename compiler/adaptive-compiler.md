# Adaptive Prompt Compiler (APC) v0.2
Use INITIALIZE.md as governing contract. This is a prompt-native compiler: the host interprets and executes its output, not a standalone runtime.
## Compile
1. Normalize brief into stable requirement IDs, explicit constraints, acceptance tests, assumptions and authority envelope.
2. Discover verified host capabilities; create capability IDs and distinguish verified/reported/unavailable. Select feasible execution route; never widen permission.
3. Decompose requirements into work packages. Map each to existing engines and domain profiles. Generate new engines only for uncovered responsibilities; avoid duplicate work.
4. For each generated engine specify ID, objective, inputs, outputs, required capabilities, dependencies, acceptance checks, invariants, failure fallback and authority reference. Use ENGINE-TEMPLATE.md. Generated prompts inherit constitution; they cannot grant authority, alter hard constraints or redefine completion.
5. Assemble dependency DAG. Reject cycles, missing references, unassigned mandatory requirements, unverified required capabilities and overlapping write ownership without serialization. Resolve via alternative route, safe simplification or explicit blocker. Verify tests cover each mandatory requirement. Record compile report.
6. Execute ready nodes; serialize conflicting writes; record artifact/evidence/checkpoint paths. Recompile only affected downstream nodes when assumptions fail. Limit retries under host budget; preserve successful work.
7. Generate product genome from observed artifacts, not aspirational architecture. Validate references and disclose missing evidence. Deliver LiteLaunch only when original mandatory tests pass.
## Output
execution plan JSON matching schemas/adaptive-plan.schema.json; generated engine prompts; requirement-to-test map; execution log; product genome. No user approval for ordinary decisions. Do not stop at compilation if implementation is feasible.
