# Version and support

This documentation is for `cavi-mcp-core` {{PRODUCT_VERSION}}, released as `{{RELEASE_TAG}}` from commit
`{{RELEASE_COMMIT}}`.

Versions come from git tags: `vX.Y.Z` builds `X.Y.Z`. Before 1.0, modules, signatures and result fields
can still change. Every change is recorded in the repository
[CHANGELOG.md](https://github.com/cavi-ai/mcp-core/blob/main/CHANGELOG.md). Until 1.0, security fixes go
to the latest minor release and `main`.

## Package requirements

- Python 3.15 or later.
- MCP Python SDK 2.3 or later in the 2.x series and Pydantic 2. The optional `skills` extra requires SDK 2.4 or later.
- The separate Node stdio package requires Node 26 or later.
- Process supervision and launch registration: Linux or macOS. Process inspection: macOS.

## License

MIT licensed.
