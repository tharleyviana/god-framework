# GOD Framework — context map

Added 2026-12-20 following the ICM (Interpretable Context Methodology)
idea: folder structure as agent architecture, a small stable entry file,
one folder one job, a contract per working folder, and a walk test an
agent with no memory can pass from the files alone.

This file is additive. Nothing was moved, renamed or deleted to create it.
The entry catalog already exists: [AGENTS.md](AGENTS.md) routes install
and setup work to [AI-INSTALL.md](AI-INSTALL.md).

## Folder contracts

| Folder | One job | Check |
|---|---|---|
| `src/god_framework/` | The Python package: models, registry, runtime, contracts | `tests/` |
| `tests/` | Behavioural evidence for the package | Test suite in CI |
| `docs/architecture/` | Design records, one file per subsystem | Dated, versioned filenames |
| `docs/onboarding/` | Express and custom setup paths | Linked from README |
| `docs/starter-pack/` | Copyable starter deployment | `scripts/build_starter_pack.py` |
| `library/agents/` | Shelf of agent definitions, one JSON per agent | `library/catalogue.json` |
| `library/skills/` | Shelf of skill definitions, one JSON per skill | `library/catalogue.json` |
| `scripts/` | Build tooling | Run from repository root |

## Walk test (2026-12-20)

- Where am I, where do I go: `AGENTS.md` then `README.md`, two reads.
- Factory versus product: `library/` and `docs/starter-pack/` are the
  factory (stable templates); user ecosystems built from them are the
  product and live outside this repository. That split is already clean.
- One home per fact: mostly true. Known exceptions below.

## Known mess, proposals only, not executed

These need Tharley's decision because each one moves or renames files:

1. `docs/architecture/` mixes current design with versioned history
   (for example `technical-architecture-v0.2.md` beside `overview.md`).
   An index file marking current versus historical would help and is
   additive; moving files would not be.
2. No per-folder `CONTEXT.md` contracts yet beyond this map. Add them
   one folder at a time, additive only, starting with `library/`.
3. Open PRs #5 (installation protocol) and #2 (portable bundles) touch
   `README.md`, `AI-INSTALL.md` and `docs/`. Land them before any
   documentation restructure so the two do not collide.
