# Version Map

## Active Version

| Version | Location | Status | Notes |
|---------|----------|--------|-------|
| **2.0.0** | `/` (root) | ACTIVE | Full pipeline: audit, lint, wire audit, Neo-Noir restyle, code review |

## Version History

| Version | Date | Description |
|---------|------|-------------|
| 2.0.0 | 2026-03-27 | Full repo pipeline: security fixes, code quality, wire audit, Neo-Noir Glass Monitor restyle, code review |
| 1.0.1 | 2026-03-14 | Documentation standardization: 27 standard files added |
| 1.0.0 | 2026-02-07 | Initial production release |

## File Inventory (2.0.0)

**Root (source)**
- `extract_logs.py` -- data extraction from OpenCode storage
- `server.py` -- HTTP server, port 8000
- `index.html` -- app shell
- `app.js` -- frontend logic
- `styles.css` -- Neo-Noir Glass Monitor design system
- `launch_viewer.sh` -- convenience launcher

**Root (compliance)**
- `run-source-linux.sh` -- Linux run script
- `run-source-mac.sh` -- macOS run script
- `run-source-windows.bat` -- Windows run script
- `CLAUDE.md` -- AI agent instructions
- `AGENTS.md` -- mirror of CLAUDE.md
- `.editorconfig` -- editor config
- `.python-version` -- Python 3.6 target
- `.gitignore` -- comprehensive exclusions
- `LICENSE` -- MIT, Jason Paul Michaels
- `VERSION_MAP.md` -- this file

**docs/**
- DOCUMENTATION_INDEX.md, ARCHITECTURE.md, INSTALLATION.md, DEVELOPMENT.md
- API.md, BUILD_COMPILE.md, DEPLOYMENT.md, FAQ.md, QUICK_START.md
- TECHSTACK.md, TROUBLESHOOTING.md, WORKFLOW.md, LEARNINGS.md, PRD.md, TODO.md

**Generated (not in git)**
- `data/index.json` -- flat session index
- `data/YYYY-MM-DD/*.json` -- per-conversation files

---

*Last Updated: 2026-03-27*
