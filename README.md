# logfmt-validator

Offline syntax checker for line-oriented logfmt `key=value` records. It checks quoting, key syntax, and duplicate keys without echoing field values, which may contain sensitive log data.

## Requirements

Python 3.11 or newer. Standard library only.

## Usage

```powershell
python logfmt_audit.py application.log
python logfmt_audit.py application.log --json
```

Supports whitespace-separated unquoted and double-quoted values with backslash escapes. Exit codes: 0 valid, 1 findings, 2 unreadable file.

## Tests

```powershell
python -m unittest -v
```

## License

MIT. See [LICENSE](LICENSE).
