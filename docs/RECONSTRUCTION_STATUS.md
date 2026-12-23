# Reconstruction Status and Evidence

## Source availability

The original Maya AI source repository was not present on this laptop. The installed application and a separate safety backup were inspected.

The installation and backup contained 9,588 matching non-log files with no hash differences. The two log files differed.

## Readable Maya-owned source identified

- `agent_host/maya.py`
- `agent_host/maya_agents/contract.py`
- `agent_host/maya_agents/host.py`
- `agent_host/maya_agents/__init__.py`
- `_internal/maya_skills/asee.py`
- `_internal/maya_skills/contract.py`
- `_internal/maya_skills/paths.py`
- `_internal/maya_skills/skill_installer.py`
- `_internal/server/maya_mcp_bridge.py`
- `_internal/maya_mcp/servers/alamtradex_mcp.py`

These files are evidence for the behavior of their respective components. They do not represent the complete Maya application.

## Compiled components identified

Important compiled modules include:

- `config/entitlements`
- `config/settings_apply`
- `server/app_mode`
- `license`
- `account_client`
- `account_login`
- `lite_mode`
- `maya_trial`
- `onboarding_gate`

These are compiled `.pyd` modules. Identifier strings found inside them are clues only; they do not establish their complete algorithms, storage formats, or security behavior.

## Verified architectural clues

### Entitlements
Identifiers include `current_tier`, `entitled_tier`, `declarations_for_plan`, `is_allowed`, `refresh_tier`, and `refresh_plan_now`. Plan names observed include `basic` and `pro`.

### Application mode
Identifiers include `MAYA_APP_MODE`, `get_app_mode`, and `get_app_mode_block`. Observed mode-related names include `cu_mode_plan`, `cu_mode_research`, and `excel_mode`.

### Settings
Identifiers include model/provider settings for LLM, voice, speech recognition, TTS, browser agents, image providers, and Lite mode.

### Maya Agents
Readable source establishes a separate-process agent harness, manifest-based entrypoints, permission checks, filesystem path restrictions, run summaries, and history records.

### Maya Skills
Readable source establishes versioned skill folders, a registry, backups, logs, skill installation, Python skill testing, and rollback behavior.

### MCP bridge
Readable source establishes a stdio MCP bridge that forwards selected tool calls to the running Maya process over its authenticated WebSocket interface.

## Licensing reconstruction warning

The compiled licensing modules expose names related to activation, device identity, plan verification, offline validation, and trial state. Their complete implementation has not been recovered.

The new activation-key workflow must be implemented and tested as a separate, documented client/server integration. It must not be described as the original Maya licensing implementation unless verified.

## Next work

1. Preserve verified readable source in the new repository.
2. Establish package metadata and test infrastructure.
3. Implement the reconstructed licensing client.
4. Implement plan entitlements and application-mode interfaces.
5. Add integration tests and document unresolved behavior.
