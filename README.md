# Safe Dead-Man Switch

A simple Windows-friendly Python dead-man switch demonstration.

## Features
- Configurable countdown
- "I'm OK" check-in/reset
- Enable/disable controls
- Local expiry alert
- Persistent timer state in `state.json`

## Safety
This version deliberately performs only a harmless local alert when the timer expires. It does not delete files, damage systems, release information, or trigger physical devices.

## Run
Requires Python 3.

```text
python dead_man_switch.py
```

No external packages are required.
