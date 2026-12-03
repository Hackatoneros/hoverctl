# Contributing

Thanks for looking. hoverctl is a small project by people who own one drone, so reports from
other X1s are as valuable as code.

## Reporting a flight

Open an issue and say: your OS, the app and firmware versions if you know them, the command you
ran, and what the drone did. For a stick or video problem, the cockpit's DETAILS panel and
`--stick-log` have what we need. **Never attach raw logcat or a `.env`**: they contain your
account details and your drone's identifiers.

## Development

```bash
uv sync                          # Python 3.11, runtime + dev dependencies
uv run hoverctl sim              # most work needs no drone
uv run ruff check . && uv run ruff format .
uv run pytest
uv run pre-commit install        # optional: lint on commit
```

- **Simulator first.** A change to the SDK, the autopilot or the cockpit should work in
  `hoverctl sim` before it goes near a drone. Say in the pull request what you flew for real.
- **Safety is not optional.** Anything that sends sticks goes through the SDK, so STOP, the dead
  man, the interlock and the limits apply. Do not add a path around them.
- **Simple and readable.** Small functions, type hints on public ones, named constants, comments
  that say *why*. The core has two dependencies (bleak, numpy); heavy ones are optional extras.
- **No vendor material.** No decompiled code, no vendor schema files, no firmware. Describe wire
  formats in your own words and encode messages by hand (`pbwire.py`).
- **No personal data.** No recordings, face photos, serial numbers, phone ids or passwords, in
  code, tests, docs or screenshots.

## Commits and pull requests

[Conventional Commits](https://www.conventionalcommits.org), one line, imperative, lowercase,
72 characters at most: `fix(sticks): send neutral after a lost heartbeat`. One logical change
per commit. Types: `feat fix refactor docs chore style perf`.

## Pictures

The vector art is drawn by `scripts/make_art.py`; the screenshots and the GIF are the cockpit
running against the simulator. Real photos of the drone are welcome in `docs/assets/`, if they
are your own and show no people.
