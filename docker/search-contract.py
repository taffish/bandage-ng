"""Offline querypaths regression with a deterministic synthetic graph and no reference database."""
import csv
from pathlib import Path
import os
import random
import re
import subprocess
import sys
import tempfile


def command(argv, expected=0, marker=None):
    proc = subprocess.run(argv, capture_output=True, text=True, timeout=60)
    out = proc.stdout + proc.stderr
    if proc.returncode != expected or (marker and marker not in out):
        print(f"stage=search command={argv[0]} exit={proc.returncode} expected={expected}", file=sys.stderr)
        print(out[-16384:], file=sys.stderr)
        raise SystemExit(proc.returncode if 0 < proc.returncode < 256 else 1)
    return out


def inspect(kind):
    rng = random.Random(72111)
    dna = "".join(rng.choice("ACGT") for _ in range(2000))
    decoy = "".join(rng.choice("ACGT") for _ in range(1200))
    aa = "".join(rng.choice("ACDEFGHIKLMNPQRSTVWY") for _ in range(120))
    codons = dict(zip("ACDEFGHIKLMNPQRSTVWY", "GCT TGT GAT GAA TTT GGT CAT ATT AAA CTT ATG AAT CCT CAA CGT TCT ACT GTT TGG TAT".split()))
    coding = "".join(codons[c] for c in aa)
    Path("graph.gfa").write_text(f"H\tVN:Z:1.0\nS\tn1\t{dna}\nS\tn2\t{decoy}\nS\tn3\t{coding}\n")
    for label, sequence, flag in (("dna", dna[200:1224], "--dna"), ("protein", aa, "--amino")):
        Path(label+".fa").write_text(">q"+label+"\n"+sequence+"\n")
        if kind == "hmmer":
            command(["hmmbuild", flag, "-n", "q"+label, label+".hmm", label+".fa"])
    for label in (["dna","protein"] if kind in ("hmmer","blast") else ["dna"]):
        query = label+(".hmm" if kind=="hmmer" else ".fa")
        args = ["BandageNG","querypaths","graph.gfa",query,label,"--searcher",kind,"--pathfasta","--hitsfasta"]
        report = command(args, marker="Queries with found paths:")
        assert re.search(r"Queries with found paths:\s+1\b",report)
        with Path(label+".tsv").open() as f:
            rows=list(csv.DictReader(f, delimiter="\t"))
        target = "n1" if label=="dna" else "n3"
        assert any(row["Query"]=="q"+label and target+"+" in row["Path"] for row in rows), rows
        for suffix in ("_paths.fasta","_hits.fasta"):
            lines=Path(label+suffix).read_text().splitlines()
            assert lines[0].startswith(">q"+label+"_") and len("".join(lines[1:]))>60
    if kind=="minimap2":
        command(["BandageNG","reduce","graph.gfa","region.gfa","--scope","aroundhits","--query","dna.fa","--searcher","minimap2","--distance","0"])
        nodes=[l.split("\t")[1] for l in Path("region.gfa").read_text().splitlines() if l.startswith("S\t")]
        assert nodes==["n1"],nodes
        command(["BandageNG","info","graph.gfa","--searcher","minimap2","--blasthits"],105,"require the BLAST searcher")
    if kind=="blast":
        command(["BandageNG","info","graph.gfa","--scope","aroundblast","--query","dna.fa","--blasthits"],marker="Node count:")
    print("querypaths-"+kind+" PASS")


if __name__=="__main__":
    if len(sys.argv)!=2 or sys.argv[1] not in ("blast","minimap2","hmmer"):
        raise SystemExit("expected blast, minimap2 or hmmer")
    with tempfile.TemporaryDirectory(prefix="bandage-search-") as work:
        start=Path.cwd()
        try:os.chdir(work);inspect(sys.argv[1])
        finally:os.chdir(start)
