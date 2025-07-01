# Contributing

Thanks for looking at this project. It's a small tool, but contributions are welcome.

## What's useful

- Bug fixes for extraction edge cases (malformed JSON, unusual part types, encoding issues)
- Support for OpenCode storage format changes across versions
- UI improvements to the conversation viewer
- Better handling of large sessions (hundreds of messages)
- Windows-specific fixes (the `.bat` script is minimal)

## How to contribute

1. Fork the repo
2. Create a branch: `git checkout -b fix/your-fix-name`
3. Make your changes
4. Test manually: run `extract_logs.py` against real OpenCode data, verify the viewer renders correctly
5. Open a pull request with a clear description of what changed and why

## Setting up locally

No build step needed. Just Python 3.6+ and a browser.

```bash
git clone https://github.com/sanchez314c/opencode-logviewer
cd opencode-logviewer
python3 server.py
```

If you don't have OpenCode data, you can create a minimal `data/index.json` with an empty array `[]` to test the UI in an empty state.

## Code style

- Python: standard library only, no third-party dependencies
- JavaScript: vanilla ES6+, no frameworks, no bundler
- Keep it simple. This is a local utility, not a production app.

## Reporting bugs

Open a GitHub issue. Include:
- Your OS and Python version
- What OpenCode version you're using
- The error output from `extract_logs.py` or browser console
- Whether the issue is in extraction or the viewer

## License

By contributing you agree your code will be released under the MIT License.
