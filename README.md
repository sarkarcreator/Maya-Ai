# Maya AI — Source Reconstruction

This repository contains a maintainable reconstruction of the Maya AI desktop assistant.

## Important
This is not claimed to be the exact original source code. The original project source was on a USB drive and was not available in the current workspace. The installed application contains compiled Python extension modules (`.pyd`) and executable files.

Recovered readable source and verified behavior will be kept distinct from newly reconstructed implementations.

## Project areas

- `src/maya/agents/` — Maya Agents runtime and registry
- `src/maya/skills/` — Maya Skills and skill evolution
- `src/maya/licensing/` — activation and license verification
- `src/maya/entitlements/` — Basic/Pro plan permissions
- `src/maya/settings/` — application settings and mode handling
- `docs/` — architecture, evidence and reconstruction notes
- `tests/` — automated tests
- `tools/` — development and inspection utilities

## Reconstruction principles

1. Preserve verified behavior from readable source files.
2. Mark inferred or newly implemented behavior as reconstructed.
3. Never copy secrets, local credentials, private keys, or `.env.local`.
4. Do not copy third-party dependencies as Maya-owned source.
5. Keep the installed application and safety backup untouched.
6. Add tests before integrating reconstructed components.
7. Document unknown behavior instead of pretending it is verified.

## Current status

Initial repository structure and evidence documentation are being prepared.
