# dat-lookup-list

[日本語](README.ja.md)

Turn a No-Intro style DAT file (XML) into a standalone HTML list of game names and SHA-1 hashes. Every value has **Copy** and **Google** buttons for quick lookup.

## Requirements

- Python 3.8+ (standard library only)

## Usage

```
python dat2lookup.py DAT [-o OUTPUT]
```

- `DAT`: path to the DAT file.
- `-o, --output`: output HTML path. Default: the DAT path with an `.html` extension. The DAT file is never overwritten.

For each `<game>`, the game `name` and the `sha1` of its first `<rom>` are listed. The page header shows the entry count.

## License

MIT. See [LICENSE](LICENSE).
