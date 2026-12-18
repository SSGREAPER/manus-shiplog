# Manus Shiplog

Manus Shiplog is a zero-dependency Python CLI that turns a small JSON milestone plan into a dated Markdown build log.

## Why it exists

Public build updates are easier to write when the dates, status, and next step live in one small file. Shiplog keeps that source structured and makes the published format predictable.

## Quick start

```bash
python3 shiplog.py plan.json --today 2026-12-18
cat BUILD_LOG.md
```

Use `-o` to choose another output path:

```bash
python3 shiplog.py plan.json -o docs/build-log.md
```

Each milestone needs `date`, `title`, and `done`. Optional `detail` adds context to the line. The optional `summary` and `next` fields make the output ready to publish.

## Test

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT
