# BandageNG

BandageNG renders assembly graphs as images and lets you explore their nodes and paths interactively.

BandageNG is developed by the [BandageNG project](https://github.com/asl/BandageNG/wiki). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `bandage-ng` · `2026.12.1-r1`

📖 **Usage guide** — Explore commands and parameters on [TAFFISH Hub](https://taffish.github.io/en/apps/bandage-ng/2026.12.1-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/bandage-ng) and [GHCR](https://github.com/taffish/bandage-ng/pkgs/container/bandage-ng).

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Graphical Interface](#graphical-interface) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

**BandageNG 2026.12.1** includes command-line and graphical tools for assembly graphs. This release targets Linux amd64.

- Select `bandage-ng` after the launcher for the upstream `BandageNG` program. Its subcommands include `info`, `image` and `querypaths`. Opening the desktop directly requires an X display.
- Select `bandage-ng-gui` for browser access. Keep the session on localhost. It has no TLS and defaults to no password.
- Bundled search tools include `makeblastdb`, `blastn`, `tblastn`, `minimap2`, `nhmmer`, `hmmsearch` and `hmmbuild`.

The optional Logan download uses the network.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`.

```sh
taf update
taf install bandage-ng 2026.12.1-r1
```

## Quick Start

Run in a writable directory containing a GFA assembly graph named `graph.gfa`. Choose a new path for `graph.svg`.

```sh
taf-bandage-ng-v2026.12.1-r1 bandage-ng image graph.gfa graph.svg
```

Open `graph.svg` in an SVG viewer to inspect the graph.

## Usage

Use `bandage-ng info` for graph statistics or `bandage-ng image` for an SVG, PNG or JPEG.

### Install and Inspect

```sh
taf update
taf install bandage-ng
taf-bandage-ng --version
taf-bandage-ng -- --version
taf-bandage-ng -- --helpall
```

To test a local checkout, run `taf install --from .` in the app directory. `docs/help.md` intentionally documents only installed-wrapper
commands.

For an interactive desktop use the built or installed launcher, which streams
the startup card and returns 130 on Ctrl-C. The short-running `taf run` command
is also suitable for headless operations; do not infer identical long-running
signal and output behavior from it.
Build and use the real target wrapper instead:

```sh
taf build
TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5801" \
TAFFISH_CONTAINER_BACKEND=docker \
target/taf-bandage-ng-v2026.12.1-r1 bandage-ng-gui \
  --port 5801 --host-port 8765
```

### Headless CLI

```sh
taf-bandage-ng bandage-ng info graph.gfa
taf-bandage-ng bandage-ng image graph.gfa graph.svg
taf-bandage-ng bandage-ng reduce graph.gfa reduced.gfa
taf-bandage-ng bandage-ng layout graph.gfa graph.layout --layoutseed 42
taf-bandage-ng bandage-ng info graph.gfa --memory
taf-bandage-ng bandage-ng querypaths graph.gfa queries.fa result --searcher blast
taf-bandage-ng bandage-ng querypaths graph.gfa long.fa long-result --searcher minimap2
taf-bandage-ng bandage-ng querypaths graph.gfa family.hmm hmm-result --searcher hmmer
```

TAFFISH automatic command mode removes ordinary shell quoting before
the container command is reconstructed. For an input or output path containing
spaces, preserve literal double quotes inside a shell-quoted argument. This
exact form is used by the real-wrapper backend checks:

```sh
taf-bandage-ng bandage-ng image \
  '"graph with spaces.gfa"' '"output with spaces.svg"'
```

`--scope aroundhits --query FILE` and `--labelhits` apply to the selected searcher; use `--searchp` for its options. Legacy `--scope aroundblast`, `--blasthits` and `--blastp` are BLAST-only. In the Graph search dialog, Select all / Deselect all applies to the query list.

Draw the component containing node `a1`:

```sh
taf-bandage-ng bandage-ng image graph.gfa component.svg \
  --scope aroundcomponent --nodes a1
```

`--nodes`, `--path`, and `--walk` accept comma-separated seeds and can be
combined. At least one seed is required with `--scope aroundcomponent`.

`--layoutseed N` accepts a non-negative integer, including zero, for reproducible
layout with the same graph and options. Omission uses a time-based seed; this is
not a promise of identical layouts across upstream versions or architectures.
`info --memory` adds approximate storage and resident-memory measurements, not
a scientific graph statistic or a guaranteed peak-memory estimate.

Option-leading arguments for the default upstream executable go after the
TAFFISH separator:

```sh
taf-bandage-ng -- --version
taf-bandage-ng -- --helpall
```

Other packaged executables remain available through automatic command mode:

```sh
taf-bandage-ng makeblastdb -version
taf-bandage-ng minimap2 --version
taf-bandage-ng hmmsearch -h
```

### TAFFISH help

```sh
taf-bandage-ng-v2026.12.1-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/bandage-ng/2026.12.1-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Graphical Interface

Start `bandage-ng-gui` with the port settings for your backend. After `BandageNG GUI is ready.`, open the printed URL, load a GFA or FASTG file and click **Draw graph** if the canvas is blank. Press Ctrl-C in the terminal to stop.

### GUI Usage

Docker:

```sh
TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5801" \
TAFFISH_CONTAINER_BACKEND=docker \
taf-bandage-ng bandage-ng-gui --port 5801 --host-port 8765
```

Podman:

```sh
TAFFISH_PODMAN_RUN_ARGS="-p 127.0.0.1:8765:5801" \
TAFFISH_CONTAINER_BACKEND=podman \
taf-bandage-ng bandage-ng-gui --port 5801 --host-port 8765
```

Apptainer shares the host network and therefore does not use Docker-style port
publishing:

```sh
TAFFISH_CONTAINER_BACKEND=apptainer \
taf-bandage-ng bandage-ng-gui --bind-address 127.0.0.1 \
  --port 8765 --host-port 8765
```

Wait for `BandageNG GUI is ready.`, then open the printed URL. To preload a
graph, pass the upstream `load` subcommand after the helper's `--`:

```sh
taf-bandage-ng bandage-ng-gui -- load graph.gfa --draw
```

The upstream `--draw` option can leave the canvas blank for a small graph in an
interactive session. When that occurs, click **Draw graph** in the left panel;
the graph is already loaded.

The helper prints the URL, SSH command, stop instruction, log directory, and
requested layout before starting the first long-running process. Readiness
requires Xvfb, twm, x11vnc, noVNC, and a visible fitted BandageNG window,
owned listening sockets, a session-specific HTTP marker, and a real RFB
handshake (or VNC authentication challenge when a password is configured).
All five components remain supervised after readiness; a critical component
failure is reported with its log. Ctrl-C returns 130 and TERM returns 143 after
bounded cleanup. Each session uses an atomically created private directory.
TERM verification targets the attached Docker/Podman client, and the controlled
terminal session process group for Apptainer. Sending TERM only to an Apptainer
runtime-parent PID does not forward it in the tested 1.5.3 environment. Use
terminal Ctrl-C for normal interactive shutdown; PID-only service-manager
integration is not supported by these wrapper examples.
Owned process groups and recorded X11 socket/lock identities are cleaned even
after early interruption; occupied/foreign endpoints are refused, not removed.
Temporary sessions are removed after a clean stop. Use `--log-dir DIRECTORY` under a writable host bind for private logs and diagnostics. Use a physical directory path (no symlink parents). Replaced endpoints or directory identities, or unconfirmed child termination, fail closed and retain diagnostics; do not remove unfamiliar files. A numeric UID without a local account receives a private NSS mapping for D-Bus inside the session only.

The default desktop is `1440x900`. The main workbench is fitted below a
48-pixel top safe area so its title and menus remain clear of noVNC chrome.
`--geometry WxH`, `--window-top-offset PX`, and `--no-fit-window` adjust this
behavior. `resize=scale` changes browser rendering, not the upstream window.

For a remote host, keep the listener on loopback and tunnel it:

```sh
ssh -N -L 8765:127.0.0.1:8765 user@server
```

noVNC is plain HTTP. A VNC password can be supplied with `--password`, but it
can appear in shell history/process listings; loopback plus SSH or a protected
site reverse proxy is the preferred boundary.

## Inputs and Outputs

| Task | Input | Key output |
| --- | --- | --- |
| GUI/load, info, image, reduce, layout | GFA/FASTG graph | interactive view, text summary, `.svg`/`.png`/`.jpg`, GFA, `.layout`/`.tsv` |
| querypaths | graph plus query FASTA (BLAST/minimap2) or HMM profile (HMMER) | TSV prefix and optional FASTA files |
| GUI Logan download | user-selected Logan accession and unitigs/contigs choice | one `.fa.zst` in a user-selected writable directory |

Run in a writable host directory or use an explicit backend bind for persistent
outputs. HOME, configuration, and temporary graph-search indexes use a private
session under `/tmp`, independent of spaces in the project or log directory.
`--log-dir` retains just the requested private diagnostics, not the temporary indexes.
With Docker's default root user, persistent private logs are root-owned; use a
site-approved matching host UID/GID or inspect them through Docker. The helper
does not loosen existing directory permissions or change ownership.

## Technical Details

Release: [v2026.12.1-r1](https://github.com/taffish/bandage-ng/tree/v2026.12.1-r1) · [Package manifest](https://github.com/taffish/bandage-ng/blob/99a144b6d88757eb4214fd000f04a31bb9a89120/taffish.toml) · Image: `ghcr.io/taffish/bandage-ng:2026.12.1-r1`

<details>
<summary>Package overview</summary>

`taf-bandage-ng` packages [BandageNG](https://github.com/asl/BandageNG), a
modern Bandage fork for visualizing and inspecting de novo assembly graphs.

Package identity:

- name: `bandage-ng`
- command: `taf-bandage-ng`
- kind: `tool`
- version: `2026.12.1-r1`
- TAFFISH packaging license: Apache-2.0
- upstream release: BandageNG `v2026.12.1`
- native image platform: `linux/amd64`

</details>

<details>
<summary>What This App Packages</summary>

BandageNG is primarily a Qt desktop application for GFA/FASTG assembly graphs,
and also exposes headless `info`, `image`, `reduce`, `layout`, and `querypaths`
subcommands. This app provides both surfaces:

- `bandage-ng-gui`: supervised Xvfb + twm + x11vnc + noVNC desktop;
- `bandage-ng`: direct launcher with clearer no-display diagnostics;
- `BandageNG`: upstream CLI through TAFFISH command mode, with the documented
  export-only correction;
- `bandage-ng-smoke`: packaging and GUI-lifecycle self-test;
- BLAST+, minimap2, and HMMER, which BandageNG invokes for graph searches.

Version `2026.12.1` adds fixed layout seeds (`--layoutseed`), updates OGDF to
2025.10, and reduces graph/sequence storage overhead. BLAST (the default),
minimap2 and HMMER searches, desktop query selection, integer/floating-point GFA
depth and connected-component scopes remain available. This package builds the
fixed official source with a two-expression GFA export correction; layout,
search and graph-analysis algorithms are unchanged. See
[the public patch record](docker/PATCHES.md).

</details>

<details>
<summary>Scope</summary>

This app supports interactive graph loading, drawing, node/path inspection,
image export, graph reduction, layout export, query-path analysis, and the
external graph-search commands used by BandageNG.

It does not assemble reads, choose a biologically appropriate graph region,
provide a shared reference database/model, or replace manual review of complex
graph visualizations.

</details>

<details>
<summary>Backend Capability Matrix</summary>

| Capability | Docker | Podman | Apptainer | Boundary |
| --- | --- | --- | --- | --- |
| CLI/headless | Supported; app requests `linux/amd64` | Supported; app requests `linux/amd64` | Supported on amd64 Linux | Docker/Podman on arm64 use emulation, not native arm64 |
| GUI/noVNC | Host loopback `-p HOST:5801` | Host loopback `-p HOST:5801` | Host-network loopback, no `-p` | Use an unused host port; site firewall policy still applies |
| Session signals | App embeds `--init`; helper handles INT/TERM | Helper handles INT/TERM without a host `catatonit` dependency | Helper handles INT/TERM in the SIF | Complete critical-process cleanup is part of the smoke contract |
| Writable state | Current directory/output bind plus `/tmp` | Current directory/output bind plus `/tmp` | Current directory/output bind plus SIF runtime `/tmp` | Temporary state stays private under `/tmp`; only an explicit `--log-dir` retains logs on the writable bind |

This successor retains the app's native `linux/amd64` support scope; switching
from the official x86-64 AppImage to source compilation does not itself establish
support for another architecture. The backend entries in `src/main.taf`
supply `--platform linux/amd64` to Docker and Podman, while `--init` is
Docker-only. Podman therefore does not require host `catatonit`; users do not
need to repeat these app-intrinsic arguments.

</details>

<details>
<summary>Resources, Network, and Dependencies</summary>

No database, machine-learning artifact, taxonomy bundle, or reusable reference
package is required for ordinary BandageNG graph work. Its project graph inputs
do not need a personal or system-wide resource installer.

The GUI contains an upstream Logan download dialog. It performs an explicit,
user-triggered HTTPS request for one accession's unitigs or contigs and can save
that project input to a chosen directory. This is not automatic discovery, a
versioned shared database, or a reusable catalog; it is not invoked by smoke or
offline graph commands. Users must review the Logan data terms and select a
writable mounted destination.

The Help/online BLAST actions open external URLs through a desktop browser;
this minimal noVNC image does not include a general web browser or relay those
URLs to your host browser. Use the upstream documentation or NCBI website in
your own browser. Local graph searches do not send sequences to those sites.

BLAST+, minimap2, and HMMER remain installed because upstream source invokes
`makeblastdb`, `blastn`, `tblastn`, `minimap2`, `nhmmer`, and `hmmsearch` from
the desktop and the command-line searchers. Its Linux executable discovery also
requires `which`, included in the explicit smoke inventory. These commands build temporary search inputs from your graph; a FASTA or HMM is a project input, not an automatically downloaded model. Removing them merely to shrink the image would leave
advertised upstream functionality incomplete.

</details>

<details>
<summary>Image and Provenance</summary>

The Dockerfile uses the exact amd64 manifest for `debian:13-slim` and compiles
the fixed official source archive, SHA-256
`d5076d3c4f53cddb27ba07e8678bfa11af819b4150e22afab913a37cbcadb620`.
It records:

- upstream tag `v2026.12.1`;
- upstream commit `735129c1b62d2e136515c2b480fa071f4727e418`;
- source digest, lexy 2025.05.0 / CLI11 2.4.2 / zstd 1.5.7 dependency digests;
- the digest of the public, export-only GFA patch;
- the pinned upstream GPL-3.0 license text.

The official source bundles OGDF 2025.10 and zlib-ng. CMake receives verified
local dependency sources and configures/builds offline; no algorithm or CPU
tuning flag is changed. Debian's Qt 6 runtime provides the desktop. Compilers,
development headers and the paired unpatched test binary stay out of the final
image. Bundled dependency notices are preserved under `/opt/bandage-ng/licenses`.

Both official 2026.11.1 and 2026.12.1 binaries write an incorrect `LN=1` when
exporting an all-N or missing-sequence node as `*`; KC/RC/FC counts can also be
reduced. The two-expression [patch](docker/gfa-export-length.patch) uses the
actual node length for these fields. It affects CLI `reduce` and desktop GFA
save, not loading, layout or search. Missing/all-N sequences can still be
represented as `*` plus the correct LN; this is the upstream representation.

The noVNC `1.7.0` and websockify `0.13.0` source archives are independently
checksummed. Debian build caches do not enter the final image, and apt lists are
removed in the same installation layers. The lightweight `twm` window manager
avoids pulling a larger desktop/rendering stack solely for window placement.
Image and SIF measurements are recorded with the current candidate verification
in `release.md`; engine size is not a network download-size guarantee.
Fixed digests verify downloaded bytes, not permanent upstream retention.
Debian APT dependencies come from live repositories and can change over time;
the Dockerfile identifies this rebuild boundary. A future build failure needs
fresh source/repository checks, not an unchecked checksum replacement.

</details>

<details>
<summary>Testing</summary>

The manifest smoke suite runs each command in a fresh offline container. It
checks real BLAST/minimap2/nucleotide and protein HMMER results, generic and legacy search switches, identity/provenance, integer/floating GFA depth preservation, upstream and launcher versions, every packaged
external search executable, a tiny GFA info path, connected-component
`reduce`, connected-component SVG rendering, GUI starting-before-ready,
HTTP/window readiness, fitted geometry, TERM 143, startup INT 130, invalid
arguments, window-manager failure before/after readiness, support-process priority on Quit, closed output, wait failure and foreign/symlink preservation.
It also checks repeated fixed-seed layouts, seed-zero acceptance, negative-seed
rejection, and short/all-N/missing-sequence GFA roundtrips.

The same exact commands are also run with a read-only image root and only an
explicit writable `/tmp`. Docker/Podman receipts, an actual read-only Apptainer
SIF derived from the same candidate OCI content, real-wrapper runs, browser
pointer/menu evidence, path-with-spaces handling, real GUI image export,
image-size profiling, and dry-run publication are final candidate gates; their
current result is reported in the release handoff rather than hard-coded into
this immutable project description.

Smoke proves packaging and a minimal functional path, not scientific
interpretation of a production assembly graph.

</details>

## Troubleshooting

- No URL yet: wait for `BandageNG GUI is ready.`; the earlier starting card is
  intentionally not a readiness claim.
- Port in use: change both the host mapping/host-network port and
  `--host-port`; for Apptainer also change `--port` to the same unused port.
- Blank or cropped desktop: use the printed geometry, try a larger
  `--geometry`, and keep `resize=scale`; only use `--no-fit-window` when native
  sizing is intentional.
- GUI closes unexpectedly: inspect the printed session log directory; the
  helper names the failed critical component and prints its log tail.
- Headless `bandage-ng` reports no display: use a CLI subcommand or launch
  `bandage-ng-gui`; bare BandageNG means desktop mode.

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: GPL-3.0-or-later.

TAFFISH packaging is Apache-2.0. BandageNG remains GPL-3.0-or-later and its
license text is preserved in the image. Upstream currently lists the BandageNG
citation as TBD. For the original Bandage publication, cite Wick et al. (2015),
*Bioinformatics*, DOI
[10.1093/bioinformatics/btv383](https://doi.org/10.1093/bioinformatics/btv383),
PMID 26099265.

- source: <https://github.com/asl/BandageNG>
- release: <https://github.com/asl/BandageNG/releases/tag/v2026.12.1>
- documentation: <https://github.com/asl/BandageNG/wiki>

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
