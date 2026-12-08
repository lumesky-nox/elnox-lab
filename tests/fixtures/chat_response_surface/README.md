# Chat response compatibility fixtures

These deterministic input sequences describe selected Hermes lifecycles at source commit `650ced15994d8afe345c0a428183676cf35239ca`. All fixtures are synthetic. The sample data names no real account, personal session or local file.

Each JSON file except `schema.json` contains an array of fixtures. The schema uses JSON Schema draft 2020-12. `inventoryIds` record provenance for each fixture.

| Field | Meaning |
|---|---|
| `initial` | Synthetic session, profile and replay watermark. |
| `transport` | Canonical owner JSON-RPC or explicitly marked legacy JSON-RPC. |
| `sequence` | Timed input. `frame` is the JSON-RPC shape for that step. Client RPC and server-initiated requests use separate kinds. `disconnect` is a harness transition without a frame. |
| `at` and `delivery` | Ordering metadata outside the frame. Duplicate content can arrive at a higher transport sequence with the same turn, segment and offset. Stale cases deliver an older generation adversarially to the client. |
| `expected` | Human-readable checkpoints, visible output, controls, terminal and restore behavior. `desktop` has mechanical expectations for the existing intake hook. |
| `provenance` and `evidence` | Origin, verification level, limitations, and pinned source anchors. |

From the root in the repository's test environment, run

```bash
scripts/run_tests.sh -j 1 --file-retries 0 tests/tui_gateway/test_chat_response_surface_fixtures.py
pnpm --dir apps/desktop exec vitest run --project ui src/app/session/hooks/use-message-stream/chat-response-fixtures.test.tsx
```

Python checks fixture shape, unique IDs, Pydantic contracts and owner-specific extensions, request/call identity, safe example data and selected behavior in the production replay ring and size-bound logic. Desktop feeds selected cases through the real event intake hook, fallback model and history normalizer. Visual snapshots, OS dialogs, real media reads, external accounts and arbitrary editor layouts are outside these checks.

The expiry, reconnect and replay-gap fixtures describe the authoritative control and stored-read outcomes expected from the gateway.

Use stable IDs, full lifecycles, explicit frame directions, deterministic values and precise evidence when adding cases. Keep private information and real credentials out of fixtures.
