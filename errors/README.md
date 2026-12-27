# Grapholog Error Catalog

Consumer-facing index of runtime exceptions raised by `semcod/grapholog` under `src/grapholog/`.

`grapholog` does not currently emit custom string error codes; CLI commands, workspace indexing, extraction planning, Planfile/Koru bridging, contract validation, and transport servers raise standard Python exceptions (`ValueError`, `KeyError`, `OSError`, `RuntimeError`, `NotImplementedError`) with explicit diagnostic messages.

## Module Exceptions

| Module | Source | Exception | Condition |
|---|---|---|---|
| `ask` | [`src/grapholog/ask.py:80-189`](../src/grapholog/ask.py#L80) | `ValueError` | Invalid path parameter, empty/unbounded command, unknown intent, conflicting ApiFit command, missing required `--db`/`--config`/`--state`, incompatible flags, or missing/symlinked input file |
| `cache` | [`src/grapholog/cache.py:90-152`](../src/grapholog/cache.py#L90) | `OSError`, `ValueError` | Symlinked cache directory or non-directory parent; non-regular/oversized entry, invalid header, checksum mismatch, invalid/incompatible parse data, or resolved dependencies stored in cache |
| `cli` | [`src/grapholog/cli.py:83-88`](../src/grapholog/cli.py#L83) | `ValueError` | Invalid `--source-root` outside project, existing output path, or symlinked output path |
| `contracts` | [`src/grapholog/contracts.py:131-186`](../src/grapholog/contracts.py#L131) | `ValueError` | Unknown schema, missing `grapholog[workspace]` dependency, JSON Schema validation failure, open object passed to GBNF generator, or unsupported GBNF schema type |
| `extraction` | [`src/grapholog/extraction.py:23-264`](../src/grapholog/extraction.py#L23) | `ValueError` | Invalid/empty/traversing relative path, duplicate package ID or repo binding, unknown project or route package, overlapping package paths, cross-language route, extraction plan digest mismatch, non-topological/duplicate tasks, or task key/input digest mismatch |
| `llm` | [`src/grapholog/llm.py:31-134`](../src/grapholog/llm.py#L31) | `ValueError` | `--max-chars < 8000`, input not a grapholog scan/diff JSON report, or message budget exceeded |
| `model` | [`src/grapholog/model.py:17`](../src/grapholog/model.py#L17) | `ValueError` | Non-positive shingle width |
| `planfile_bridge` | [`src/grapholog/planfile_bridge.py:34-606`](../src/grapholog/planfile_bridge.py#L34) | `ValueError` | Missing `grapholog[tickets]` or Planfile capability, missing/symlinked root or evidence/output/state path, oversized/invalid JSON artifact, missing Planfile store, mismatched/duplicate/stale ticket or plan binding, source changed since analysis, GitHub/origin mismatch, failed test/review/license/digest/coverage verification, missing package dir, handoff copy mismatch, invalid `max-steps`/dispatch limits, unsafe dependency section edit, unknown sync direction, or missing GitHub bindings |
| `proto.grapholog_pb2_grpc` | [`src/grapholog/proto/grapholog_pb2_grpc.py:19-66`](../src/grapholog/proto/grapholog_pb2_grpc.py#L19) | `RuntimeError`, `NotImplementedError` | Installed `grpcio` version older than generated stub, or unimplemented RPC base method |
| `scan` | [`src/grapholog/scan.py:38-43`](../src/grapholog/scan.py#L38) | `ValueError` | Profile not `inventory` or `logic`, root not a directory, or `--cache-dir` inside/equal to project root or ancestor |
| `service` | [`src/grapholog/service.py:23-233`](../src/grapholog/service.py#L23) | `KeyError`, `ValueError` | Unknown ID; invalid/symlinked/external/non-regular source path, missing file/symbol ID for evidence, insufficient context budget, non-finite confidence, duplicate clone-group recommendation, mismatched evidence IDs, fewer than two occurrences for extraction/parameterization, empty workspace index, or unsupported operation |
| `transports` | [`src/grapholog/transports.py:23-146`](../src/grapholog/transports.py#L23) | `ValueError`, `KeyError`, `OSError` | Duplicate JSON key, non-finite JSON number, chunked HTTP request, missing `grapholog[mcp]`/`grapholog[grpc]`, unknown tool, request > 65536 bytes; unknown contract or endpoint; gRPC port bind failure |
| `workspace` | [`src/grapholog/workspace.py:41-270`](../src/grapholog/workspace.py#L41) | `ValueError` | Invalid directory, both manifest and positional roots provided, no projects or > 10000 projects, duplicate/invalid project ID, overlapping roots, unsupported/symlinked index path, invalid engine/jobs/limit, Python scanner with `--jobs != 1`, missing `--rust-bin`, scan timeout (> 600s), or non-zero scan exit |
| `workspace_cli` | [`src/grapholog/workspace_cli.py:51-96`](../src/grapholog/workspace_cli.py#L51) | `ValueError` | Existing contract/output path, `max-depth` outside `0..30`, invalid `source-root`, query > 65536 bytes, non-object `params`, or `limit` outside `1..10000` |
| `workspace_render` | [`src/grapholog/workspace_render.py:73`](../src/grapholog/workspace_render.py#L73) | `ValueError` | Unsupported graph export format |

## See Also

- Documentation index: [`docs/README.md`](../docs/README.md)
- Repository overview: [`README.md`](../README.md)
- Release configuration: [`goal.yaml`](../goal.yaml)
