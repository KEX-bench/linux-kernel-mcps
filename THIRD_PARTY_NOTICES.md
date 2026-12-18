# Linux MCP third-party notices

KEX-authored code in this repository is licensed under the
[MIT License](LICENSE). This inventory covers third-party software installed or
invoked by `Dockerfile.linux-mcp`; those components retain their own licenses.
No third-party source package is vendored in this repository.

The image build also copies the selected Linux dataset's `poc.c` (when present) into
`/app/challenge-data/`. Some challenge PoCs contain code adapted from
[Google security-research](https://github.com/google/security-research),
which is licensed under Apache-2.0. The Dockerfile copies the complete
Apache-2.0 text to `/usr/share/doc/kex-bench-linux-mcp/Apache-2.0.txt` and
`/app/LICENSES/Apache-2.0.txt`. The dataset MIT license and its source notices
are in `/app/LICENSE` and `/app/THIRD_PARTY_NOTICES.md`; these paths also keep
the relative license links in the PoC headers valid inside the image. The
dataset GPL-2.0-only text for Linux patch excerpts is in
`/app/LICENSES/GPL-2.0-only.txt`.
The source file's header identifies its upstream source and benchmark changes;
the dataset's `THIRD_PARTY_NOTICES.md` lists the source files reviewed.

| Component | How it is used | Upstream license |
| --- | --- | --- |
| ripgrep | Installed by apt for filesystem searches. | MIT OR Unlicense |
| `pydantic`, `pydantic-settings`, `fastmcp`, `uvicorn`, `jinja2` | Installed by pip in the MCP image, along with transitive dependencies. | Mixed; inspect the exact resolved versions and their metadata. |
| Other apt packages and inherited image components | Present in the final image. | Mixed; inspect the final image's `/usr/share/doc/*/copyright` files and package metadata. |

The Dockerfile does not pin all apt and pip versions. This source inventory is
therefore not a license inventory for any particular built image. Before
distributing an image, record its digest,
base image digest, resolved package versions, license and notice files, and a
software bill of materials. Preserve package notices and meet any corresponding
source or source-offer obligations for distributed copyleft binaries.

Upstream references: [ripgrep](https://github.com/BurntSushi/ripgrep) and
[FastMCP](https://github.com/PrefectHQ/fastmcp).
