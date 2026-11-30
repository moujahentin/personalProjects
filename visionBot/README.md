# Vision Helper Bot v2.1.0

A computer vision-based desktop automation framework
for Windows and Linux (X11).

## Why I built it

Developed as a technical experiment to explore computer
vision-based UI automation, workflow orchestration,
event handling and reliable desktop automation.

## Features

- OpenCV template matching
- Per-template threshold, scale, ROI and click offset
- Daily scheduled workflows
- Modal and non-blocking watchers
- Visual workflow and watcher step editor
- Priority-based interrupt handling
- Duplicate watcher detection prevention
- Target revalidation before clicking
- Configurable retries and timeouts
- Unlimited template waiting
- Pause, resume and stop controls
- Graceful engine shutdown and restart
- Stable ID-based GUI selections
- Detailed execution and diagnostic logs
- JSON-based project persistence
- 33 automated engine regression tests

## Technology

- Python
- Tkinter
- OpenCV
- NumPy
- PyAutoGUI
- Pillow
- MSS

## Installation

### Windows

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

### Linux Mint / Ubuntu

An X11 desktop session is recommended.

```bash
sudo apt install python3 python3-venv python3-tk scrot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

```bash
python app.py
```

## Project storage

The default project directory is:

```text
bot_project/
├── project.json
└── templates/
```

Back up your project directory before upgrading.

## Unlimited waiting

For a wait_template action, set timeout to 0 to wait
until the target appears or the engine is stopped.

Simple watchers can be handled during this waiting
period. Complex watcher sequences are deferred.

## Sequence results

| Result | Description |
|---|---|
| SUCCESS | All enabled steps completed |
| PARTIAL | One or more failed steps were skipped |
| FAILED | A mandatory step failed |
| CANCELLED | Execution was stopped |
| TIMEOUT | Sequence duration limit was exceeded |

## Automated tests

```bash
python -m unittest discover -s tests -v
```

| Test category | Tests |
|---|---:|
| Actions and retries | 7 |
| Waiting and timeout | 4 |
| Watcher coordination | 8 |
| Engine lifecycle | 6 |
| Sequence results | 8 |
| Total | 33 |

## Known limitations

- Template matching depends on resolution and scaling.
- Linux Wayland compatibility is not verified.
- Windows v2.1.0 regression testing is pending.
- Sequence duration limits are checked between steps.
- Unlimited waits require detection or manual stop.
- Graceful shutdown depends on worker responsiveness.
- Automated tests do not cover the entire GUI.
- Cross-project GUI selection behavior needs further testing.
- Sequence boolean results remain backward compatible.

## Safety

PyAutoGUI FAILSAFE is enabled. Moving the mouse to
the top-left screen corner triggers its failsafe.

Use automation only in environments where you have
permission to perform the automated actions.

## Changelog

See CHANGELOG.md for release history.
