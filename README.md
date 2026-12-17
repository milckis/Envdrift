# envdrift

[![CI](https://github.com/milckis/envdrift/actions/workflows/ci.yml/badge.svg)](https://github.com/milckis/envdrift/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen.svg)

Stop shipping broken deploys because someone added `process.env.STRIPE_KEY` and forgot `.env.example`.

`envdrift` is a zero-dependency CLI that compares three things and fails CI when they disagree:

1. Environment variables **read in your code** (Python, JS/TS, Go, Ruby, Rust, Java/Kotlin, PHP)
2. Variables documented in **`.env.example`**
3. Variables set in your local **`.env`**

## Why envdrift?

Keeping `.env.example` up to date by hand works until it doesn't. A new teammate clones the repo, copies the example file, and the app crashes on a variable nobody documented. `envdrift` makes that a failing CI check instead of a surprise in production.

- **Zero dependencies**: pure Python standard library
- **Multi-language**: one tool for polyglot repos
- **CI-friendly**: clear exit codes and JSON output
- **Fast**: a plain file scan, no code execution

## Install

```bash
git clone https://github.com/milckis/envdrift.git
cd envdrift
pip install .
```

Or with pipx:

```bash
pipx install .
```

## Usage

Scan the current directory:

```bash
envdrift
```

Scan a specific project:

```bash
envdrift path/to/project
```

Also fail on stale or extra variables:

```bash
envdrift --strict
```

Ignore specific variables (repeat the flag for more):

```bash
envdrift --ignore DEBUG --ignore PORT
```

Machine-readable output:

```bash
envdrift --format json
```

## Example output

```text
Used in code but missing from the example file:
  STRIPE_KEY  (src/billing.ts:12)
Documented but never read in code (stale?):
  OLD_FLAG
```

## What it reports

| Check | Meaning | Fails by default |
|-------|---------|:---:|
| Undocumented | Read in code, missing from `.env.example` | Yes |
| Unset | In `.env.example`, missing from your `.env` | Yes |
| Unused | In `.env.example`, never read in code | `--strict` only |
| Extra | In `.env`, missing from `.env.example` | `--strict` only |

If `.env` doesn't exist (typical in CI), the local-env checks are skipped.

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | No blocking drift |
| 1 | Drift found |
| 2 | Bad arguments |

## Use in CI

```yaml
- uses: actions/setup-python@v5
  with:
    python-version: "3.12"
- run: pip install git+https://github.com/milckis/envdrift.git
- run: envdrift --strict
```

## Detected patterns

| Language | Patterns |
|----------|----------|
| Python | `os.getenv("X")`, `os.environ["X"]`, `os.environ.get("X")` |
| JS / TS | `process.env.X`, `process.env["X"]`, `import.meta.env.X` |
| Go | `os.Getenv("X")`, `os.LookupEnv("X")` |
| Ruby | `ENV["X"]`, `ENV.fetch("X")` |
| Rust | `env::var("X")` |
| Java / Kotlin | `System.getenv("X")` |
| PHP | `getenv('X')` |

Common system variables (`PATH`, `HOME`, `NODE_ENV`, `CI`, and similar) are ignored by default. `node_modules`, `.git`, virtualenvs, and build folders are skipped.

## Limitations

- Dynamic lookups such as `process.env[name]` can't be detected.
- Detection is pattern-based, so a match inside a comment or string can show up as a false positive. Use `--ignore` to silence it.

## Development

```bash
pip install -e ".[dev]"
pytest
```

Contributions are welcome. Open an issue or a pull request.

## License

[MIT](LICENSE)
