# Changelog

## [2.1.0] - 2026-11-30

### Added

- Linux Mint / X11 installation documentation.
- Unlimited template waiting with timeout_s=0.
- Cooperative simple watcher handling during waits.
- Explicit sequence result reporting.
- Improved template matching diagnostics.
- 33 automated engine regression tests.

### Fixed

- Failed click actions now respect retry settings.
- Improved monotonic timeout handling.
- Duplicate watcher interrupts are prevented.
- Complex watcher handlers execute without reentrancy.
- Watcher targets are revalidated before clicking.
- Stale watcher detections are discarded.
- Engine restart clears previous watcher state.
- Duplicate engine starts are prevented.
- Graceful shutdown waits for worker threads.
- Settings and project loading are guarded during execution.
- GUI selections are preserved using stable object IDs.
- Removed steps are detached from the step editor.

### Compatibility

- Existing project JSON structure retained.
- Existing boolean sequence results retained.
- Tested on Linux Mint using X11.
- Windows regression testing remains pending.

## [2.0]

- Template-based desktop automation.
- Daily scheduled workflows.
- Modal and non-blocking watchers.
- Workflow and watcher step editors.
- JSON project persistence.
