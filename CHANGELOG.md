# Changelog

Versions come from git tags; a pull request adds its lines under Unreleased and never edits a version.

## Unreleased

## 0.1.9 - 2026-12-20

### Added

- Python `Server` and Node `runStdio` can serve a shared Agent Skills directory. Pass `skills` to expose instructions and supporting files through the beta MCP Skills extension. Hosts can verify each file against its manifest.
- The Node stdio server supports MCP 2026-07-28 discovery, strict tool schemas, cancellation and the same structured failures as Python. The Node package installs from the Git repository and has its own version.

### Changed

- Install `cavi-mcp-core[skills]` to serve skills with Python SDK 2.4 or later in the 2.x series. Tool-only servers can keep SDK 2.3.
- Consumer updates check resolved pins in isolation before merging. Git upgrades include marker-specific sources and verify private dependencies against the existing lockfile.

### Fixed

- `files.digest()` detects permission changes during hashing even when the filesystem reports the same timestamp.

## 0.1.8 - 2026-11-19

### Added

- `proc.run` and `proc.run_sync` take `input`, text or bytes written to the command's standard input.
- `lock.FileLock(path, follow=False)` refuses a lock file that is a symbolic link.
- `files.inside(workspace, path, strict=True)` also refuses control characters and any symbolic link in the path.

## 0.1.7 - 2026-11-19

### Added

- `lock.FileLock` is a cross-process file lock, re-entrant in the holding thread, and `lock.held` probes one without creating it.
- `apps.program` finds a command-line program on `PATH`, then where Homebrew installs it.
- `media.png_content` returns an image as PNG tool result content, optionally scaled to a long-side edge.

## 0.1.6 - 2026-11-19

### Added

- `supervision.run_group` supervises one command's process group under the configured owner, with separate stdout and stderr files, time, memory and cancellation limits.

### Changed

- `files.digest` streams the file, takes an optional `limit` (`None` for any size) and refuses a file whose status-change time moves while hashed.

### Fixed

- `compact_schema` drops a `discriminator` whose `mapping` names a definition it inlines, so no mapping points at a missing definition.

## 0.1.5 - 2026-11-18

### Added

- `workspace.new_output_directory` removes a new output directory when the operation filling it fails; `remove_tree` and `remove_scratch` remove trees that contain read-only files and report leftovers.

## 0.1.4 - 2026-11-16

### Added

- `media` writes and checks animation frame receipts and runs one bounded command into a new directory; install `cavi-mcp-core[media]` for Pillow.
- `workspace` resolves a server's workspace root from its environment variable and confines input files and new output directories to it.
- Documentation in `docs/mcp-core/source`, built and verified in CI and published with each release; the results and errors reference is the contract every server links to.

### Changed

- Process sampling and `ps` inventories allow 10 seconds, so supervision keeps working on a busy host.

### Fixed

- A tool whose `Result` fails validation reports an unknown outcome instead of a rejected argument, since the tool may already have acted.

## 0.1.3 - 2026-11-09

### Added

- Register owned subprocess launches before execution and retain process identities for cleanup.
- Supervise resident workers with durable completion and helper-retirement receipts.
- Inspect process resource use, sample stacks, and clean up only matching observed processes.
- Create operation-journal records without overwriting an existing record.

## 0.1.2 - 2026-11-06

### Changed

- Tool arguments reject undeclared fields before execution.
- Tool descriptions omit Python source indentation.
- Schemas share repeated validation rules and shorten equivalent unions, fixed
  tuples, and single-use references while retaining parameter descriptions and bounds.
- The package version is read from the release tag.
- Requires Python 3.15 or newer; CI lints and tests once, on Linux with Python 3.15; a green `main` dispatches `server-merged` to game-art-pipeline, whose pin bot moves it to that commit.

## 0.1.1 - 2026-11-04

### Added

- `apps`: application lookup by override, default location and `PATH`; macOS bundle lookup by identifier with `AppUnavailable` and `AppMismatch`; version and running-process probes.

## 0.1.0 - 2026-11-04

### Added

- `Server` with compact tool schemas, anticipated-error reporting and one structured failure for every tool error, including unknown tools.
- `Result`, `VariantResult`, `OperationRejected`, `OperationUnknown` and `failure` result contracts.
- Schema compaction and variant validation helpers.
- Bounded subprocess runner with process-group termination.
- Workspace-confined bounded file reads and an atomic JSON operation journal.
