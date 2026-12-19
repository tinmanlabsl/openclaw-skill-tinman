# OpenClaw skill improvement checklist

Use temporary workspaces and synthetic session exports. The host owns enforcement.

## Verified locally

- [x] Keep help, policy checks and bridge status usable with optional packages absent.
- [x] Read both export layouts, suppress duplicates and report incomplete scans.
- [x] Keep v1 output as the default and isolate v2 events in a separate file.
- [x] Check the default bridge port and an explicit override.
- [x] Test recovery after a writer restart and an unavailable event destination.
- [x] Inspect a missing, partial or corrupt stream without writing to it.

## Before release

- [ ] Verify watcher shutdown, fallback and restart behavior under sustained load.
- [ ] Delegate shared capture and policy evaluation to the optional skills library with parity tests for legacy records.
