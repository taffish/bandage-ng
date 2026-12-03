taf-bandage-ng 2026.12.1-r1

Purpose:
  Inspect GFA/FASTG assembly graphs in a browser-served BandageNG desktop, or
  run reproducible graph info, render, reduce, layout and querypaths commands.

Usage:
  taf-bandage-ng -- --version
  taf-bandage-ng -- --helpall
  taf-bandage-ng bandage-ng-gui --help

Start the GUI with Docker:
  TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5801" \
  TAFFISH_CONTAINER_BACKEND=docker \
    taf-bandage-ng bandage-ng-gui --port 5801 --host-port 8765

Start the GUI with Podman:
  TAFFISH_PODMAN_RUN_ARGS="-p 127.0.0.1:8765:5801" \
  TAFFISH_CONTAINER_BACKEND=podman \
    taf-bandage-ng bandage-ng-gui --port 5801 --host-port 8765

Start the GUI with Apptainer:
  TAFFISH_CONTAINER_BACKEND=apptainer \
    taf-bandage-ng bandage-ng-gui --bind-address 127.0.0.1 \
      --port 8765 --host-port 8765
  Apptainer shares the host network and has no -p mapping; use an unused port.

GUI steps:
  1. Wait for "BandageNG GUI is ready.", then open the printed URL, e.g.
     http://127.0.0.1:8765/vnc.html?autoconnect=1&resize=scale
  2. Load a GFA/FASTG graph, draw and inspect nodes, paths or graph searches.
  3. Press Ctrl-C in the launching terminal to stop the complete session.
  Preload a graph with:
    taf-bandage-ng bandage-ng-gui -- load graph.gfa --draw
  If the upstream canvas is still blank, click "Draw graph" in the left panel.
  For retained private logs, supply --log-dir in a writable project directory.

Remote GUI access:
  Keep the service on loopback and run locally:
    ssh -N -L 8765:127.0.0.1:8765 user@server
  Open the same localhost URL. noVNC has no TLS and no password by default.

Headless graph tasks:
  taf-bandage-ng bandage-ng info graph.gfa
  taf-bandage-ng bandage-ng image graph.gfa graph.svg
  taf-bandage-ng bandage-ng reduce graph.gfa reduced.gfa
  taf-bandage-ng bandage-ng layout graph.gfa graph.layout --layoutseed 42
  taf-bandage-ng bandage-ng querypaths graph.gfa queries.fa result --searcher blast
  taf-bandage-ng bandage-ng querypaths graph.gfa long.fa long-result --searcher minimap2
  taf-bandage-ng bandage-ng querypaths graph.gfa family.hmm hmm-result --searcher hmmer

Paths containing spaces:
  Preserve each such path as a literal quoted argument:
    taf-bandage-ng bandage-ng image \
      '"graph with spaces.gfa"' '"output with spaces.svg"'

Draw one complete connected component:
  taf-bandage-ng bandage-ng image graph.gfa component.svg \
    --scope aroundcomponent --nodes NODE_ID
  Use --path NAME or --walk NAME instead of/in addition to --nodes. Multiple
  seeds are comma-separated. At least one seed is required.

Inputs and outputs:
  BLAST (default) and minimap2 take query FASTA; HMMER takes a local HMM profile.
  To draw matching nodes, use --scope aroundhits --query FILE --searcher NAME.
  --blasthits, --blastp and --scope aroundblast are BLAST-only legacy forms.
  Images: .svg, .png or .jpg. Layout output: .layout or .tsv.
  Reduce writes GFA; querypaths writes a TSV prefix and optional FASTA files.
  --layoutseed N fixes the layout seed (N >= 0); omission uses a time-based seed.
  Work in a writable directory so output paths remain available on the host.

Runtime boundaries:
  This package targets native linux/amd64. Docker/Podman on
  arm64 use app-declared amd64 emulation; this is not native arm64 support.
  Apptainer requires an amd64 Linux host.
  The GUI's Logan download action is explicit network I/O for one accession;
  it is not a packaged reusable resource. Save it to a writable mounted path.
  Normal offline graph inspection and smoke do not download data.
  --password can be visible in shell history/process lists. Prefer loopback + SSH.

More documentation: https://github.com/taffish/bandage-ng
