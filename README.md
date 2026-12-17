# Envdrift
Zero-dependency CLI that catches drift between env vars used in your code, .env.example, and .env. CI-friendly.
envdrift

Stop shipping broken deploys because someone added `process.env.STRIPE_KEY` and forgot `.env.example`.

`envdrift` is a zero-dependency CLI that compares three things and fails CI when they disagree:

1. Environment variables **read in your code** (Python, JS/TS, Go, Ruby, Rust, Java/Kotlin, PHP)
2. Variables documented in **`.env.example`**
3. Variables set in your local **`.env`**

## Install

```bash
pip install .        # or: pipx install .
```

## Usage

```bash
envdrift                      # scan current directory
envdrift path/to/project
envdrift --strict             # also fail on stale/extra variables
envdrift --ignore DEBUG --ignore PORT
envdrift --format json        # machine-readable output
```

Example output:

```
Used in code but missing from the example file:
  STRIPE_KEY  (src/billing.ts:12)
Documented but never read in code (stale?):
  OLD_FLAG
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | No blocking drift |
| 1 | Variables used but undocumented, or documented but unset in `.env` |
| 2 | Bad arguments |

`--strict` also fails on unused and extra variables. If `.env` doesn't exist (typical in CI), the local-env checks are skipped.

## CI

```yaml
- run: pip install envdrift
- run: envdrift --strict
```

## Detected patterns

`os.getenv` / `os.environ[...]`, `process.env.X`, `import.meta.env.X`, `os.Getenv`, `ENV["X"]`, `env::var("X")`, `System.getenv("X")`, `getenv('X')`.
Common system variables (`PATH`, `HOME`, `NODE_ENV`, `CI`, ...) are ignored by default. Dynamic lookups like `process.env[name]` can't be detected.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT
