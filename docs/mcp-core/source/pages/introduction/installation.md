# Installation

## Requirements

- Python 3.15 or later and [uv](https://docs.astral.sh/uv/).
- MCP Python SDK 2.3 or later in the 2.x series and Pydantic 2, installed with the package.
- Process supervision and launch registration need Linux or macOS; process inspection needs macOS.

## Add it to a server project

```sh
uv add cavi-mcp-core
```

The `media` module reads PNG frames with Pillow; add it with `uv add "cavi-mcp-core[media]"`.
To serve [Agent Skills](../guides/writing-a-server.md#bundle-agent-skills), use
`uv add "cavi-mcp-core[skills]"`. This selects MCP SDK 2.4 or later in the 2.x series with YAML support.

The package has no command of its own. Import its modules from your server:

```python
from cavi_mcp_core.server import READ_ONLY, Server
from cavi_mcp_core.contracts import Result
```

## Node

Install the Node stdio server from the same release tag with Node 26 or later.

```sh
npm install github:cavi-ai/mcp-core#{{RELEASE_TAG}}
```

The Node package has a separate npm version. The Git tag selects the implementation
that matches this documentation.

## Work from a checkout

```sh
git clone https://github.com/cavi-ai/mcp-core.git
cd mcp-core
uv sync --locked --dev
```

The checks are in [Testing](../reference/testing.md).
