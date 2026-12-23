# Maya AI — Dependency Map

## Recovered Python modules

### 1. Maya RPC client
File: `recovered/agent_host/maya.py`

Standard-library dependencies:
- base64
- hashlib
- json
- os
- socket
- struct
- time

Purpose: WebSocket RPC communication with the running Maya HUD process.

### 2. Maya Agents
Files:
- `recovered/agent_host/maya_agents/__init__.py`
- `recovered/agent_host/maya_agents/contract.py`
- `recovered/agent_host/maya_agents/host.py`

External dependency:
- PyYAML (`yaml`)

Internal dependency:
- `maya_agents`

Purpose: Agent registry, workspace contract, manifest loading, subprocess execution and permission enforcement.

### 3. Maya Skills
Files:
- `recovered/_internal/maya_skills/asee.py`
- `recovered/_internal/maya_skills/contract.py`
- `recovered/_internal/maya_skills/paths.py`
- `recovered/_internal/maya_skills/skill_installer.py`

External dependency:
- requests

Internal dependencies:
- config
- config.python_runtime
- env_local_store
- maya_skills
- tool
- tool.llm_client
- tool.paths

Purpose: Skill installation, versioning, testing, execution, backup and rollback.

### 4. MCP Bridge
File: `recovered/_internal/server/maya_mcp_bridge.py`

External dependencies:
- mcp
- websockets

Purpose: stdio MCP server forwarding selected tool calls to Maya.

### 5. AlamTradex MCP
File: `recovered/_internal/maya_mcp/servers/alamtradex_mcp.py`

Standard-library dependencies:
- datetime
- json
- os
- sys
- time
- urllib

Purpose: Local AlamTradex trading API integration.

## Reconstruction notes

- Internal imports are not yet fully recovered.
- Third-party dependencies must be declared separately.
- Do not assume the installed Python environment is the final development environment.
- Agent permissions and real-money trading safeguards must be preserved.
- Reconstructed modules must have independent tests.
- Do not include credentials or local environment files in this repository.
