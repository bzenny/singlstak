# Reference runtime v0.3
Python 3.10+, standard library only. Run from repository root:
```sh
python -m runtime.singlestak compile examples/intent.json > plan.json
python -m runtime.singlestak validate-plan plan.json
python -m runtime.singlestak pack examples/intent.json task.stak.zip
python -m runtime.singlestak validate-genome genome/example.json
python -m unittest discover -s tests -v
```
The compiler accepts normalized JSON, not raw prose; use SINGLE-STAK.md in a capable LLM to normalize intent and adapt the baseline. Capability IDs are caller assertions, not runtime probes. Authority references are labels, not permissions. The deterministic compiler generates one work package per requirement and no inferred dependencies; agents refine architecture and dependencies. Pack includes all required prompt/schema inputs and hashes, does not execute engines, and refuses to overwrite an existing archive. No network or provider API. Genome validation checks structure, references, dependency cycles, path containment (with --project), and evidence presence; --release checks mandatory status declarations but does not verify truth, file hashes, checkpoint authenticity or run tests. Schema checker supports only the keywords in the pinned schemas; not general JSON Schema conformance.
