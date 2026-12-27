# Grapholog Documentation Index

Index of `semcod/grapholog` documentation, contracts, release reports, and operational catalogs.

## Overview & Release History

- [README.md](../README.md) — Grapholog overview, installation, CLI/MCP/REST/gRPC usage, Planfile/Koru ticket workflow, and cache/parallelism reference
- [CHANGELOG.md](../CHANGELOG.md) — Changelog
- [VERSION](../VERSION) — Current package version
- [goal.yaml](../goal.yaml) — Release and verification goal configuration
- [THIRD_PARTY_NOTICES.txt](../THIRD_PARTY_NOTICES.txt) — Third-party dependency notices

## Evaluation & Benchmark Reports

- [RAPORT.html](../RAPORT.html) — Current release report (tickets/Koru integration)
- [RAPORT-0.4.0.html](../RAPORT-0.4.0.html) — Workspace index and 200-project report (0.4.0)
- [RAPORT-0.3.0.html](../RAPORT-0.3.0.html) — Cache and parallel scanning report (0.3.0)
- [RAPORT-0.2.0.html](../RAPORT-0.2.0.html) — Optimization report (0.2.0)
- [RAPORT-0.1.0.html](../RAPORT-0.1.0.html) — Initial release report (0.1.0)

## Contracts & Schemas

- [contracts/context.schema.json](../contracts/context.schema.json) — LLM context packet schema
- [contracts/extraction-config.schema.json](../contracts/extraction-config.schema.json) — Extraction catalog configuration schema
- [contracts/extraction-plan.schema.json](../contracts/extraction-plan.schema.json) — Extraction DAG plan schema
- [contracts/graph.schema.json](../contracts/graph.schema.json) — Workspace graph export schema
- [contracts/grapholog.proto](../contracts/grapholog.proto) — gRPC protobuf v3 contract
- [contracts/openapi.json](../contracts/openapi.json) — OpenAPI 3.1.1 REST specification
- [contracts/refactor.schema.json](../contracts/refactor.schema.json) and [contracts/refactor.gbnf](../contracts/refactor.gbnf) — Refactoring proposal schema and GBNF grammar
- [contracts/request.schema.json](../contracts/request.schema.json) and [contracts/request.gbnf](../contracts/request.gbnf) — Query request schema and GBNF grammar
- [contracts/response.schema.json](../contracts/response.schema.json) — Query response schema
- [contracts/task-result.schema.json](../contracts/task-result.schema.json) and [contracts/task-result.gbnf](../contracts/task-result.gbnf) — Executor task result schema and GBNF grammar
- [contracts/ticket-proposal.schema.json](../contracts/ticket-proposal.schema.json) and [contracts/ticket-proposal.gbnf](../contracts/ticket-proposal.gbnf) — Ticket proposal schema and GBNF grammar
- [contracts/workspace-config.schema.json](../contracts/workspace-config.schema.json) — Workspace manifest configuration schema

## Error Catalog

- [errors/README.md](../errors/README.md) — Consumer error catalog (tracked under the governance workstream companion ticket)

## Examples & Governance

- [examples/](../examples/) — Sample projects (`A/`, `B/`), extraction catalog (`extraction/`), and workspace demo (`workspace/`)
- [results/](../results/) — Generated benchmark and example artifacts
- [.governance/AGENT_DECISIONS.md](../.governance/AGENT_DECISIONS.md) — Governance decision records
