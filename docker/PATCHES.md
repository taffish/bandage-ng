# BandageNG 2026.12.1 packaging patch

Base: official commit `735129c1b62d2e136515c2b480fa071f4727e418`.
The upstream application remains GPL-3.0-or-later.

`gfa-export-length.patch` changes two expressions in `graph/gfawriter.cpp`.
GFA output represents missing/all-N sequence with `*`; its one-character
representation is not the node length. Write `LN` from `node.getLength()` and
use that same length when reconstructing the existing KC/RC/FC count tags.
The reader, graph model, depth calculation, layout and search algorithms are
unchanged. All-N output may still be represented as `*` with its correct LN;
this patch does not change that upstream representation choice.

The official 2026.12.1 and 2026.11.1 Linux binaries both reproduce the defect.
The maintainer authorized this export-only patch and fixed-source compilation
on 2026-12-02. A paired unpatched executable is produced by the build's optional
`upstream-comparison` target for regression evidence, not included in the runtime
image. Full content/GUI/backend checks run after building, not as render gates
inside the Dockerfile. Reassess and remove the patch when upstream fixes it.
