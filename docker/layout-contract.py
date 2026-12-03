"""Offline regression for fixed layout seeds and short/all-N graph records."""
import hashlib
from pathlib import Path
import subprocess
import tempfile


def run(root, *argv, reject=False):
    result = subprocess.run(['BandageNG', *argv], cwd=root, capture_output=True,
                            text=True, timeout=45)
    if (result.returncode != 0) != reject:
        raise RuntimeError(f'{argv}: exit={result.returncode}\n{result.stdout}\n{result.stderr}')
    return result.stdout + result.stderr


with tempfile.TemporaryDirectory(prefix='bandage-layout-') as directory:
    root = Path(directory)
    sequences = {'alpha': 'A', 'short': 'ACGTACGT', 'long': 'ACGT'*100,
                 'allN': 'N'*31, 'missing': '*'}
    graph = 'H\tVN:Z:1.0\n' + ''.join(
        f'S\t{name}\t{seq}' + ('\tLN:i:43' if seq == '*' else '') + '\n'
        for name, seq in sequences.items())
    graph += ''.join(f'L\t{one}\t+\t{two}\t+\t0M\n' for one, two in
                     [('alpha', 'short'), ('short', 'long'), ('long', 'allN'), ('allN', 'missing')])
    (root/'graph.gfa').write_text(graph)
    for name in ('first.layout', 'second.layout'):
        run(root, 'layout', 'graph.gfa', name, '--layoutseed', '42')
    first = (root/'first.layout').read_bytes()
    assert len(first) > 40 and first == (root/'second.layout').read_bytes()
    run(root, 'layout', 'graph.gfa', 'zero.layout', '--layoutseed', '0')
    assert (root/'zero.layout').stat().st_size > 40
    run(root, 'layout', 'graph.gfa', 'negative.layout', '--layoutseed', '-1', reject=True)
    assert not (root/'negative.layout').exists()
    run(root, 'reduce', 'graph.gfa', 'roundtrip.gfa')
    rows = {f[1]: f for line in (root/'roundtrip.gfa').read_text().splitlines()
            if (f := line.split('\t'))[0] == 'S'}
    assert set(rows) == set(sequences), rows
    for name, sequence in sequences.items():
        if sequence == '*' or set(sequence) == {'N'}:
            expected = 43 if sequence == '*' else len(sequence)
            assert rows[name][2] == 'N'*expected or (
                rows[name][2] == '*' and f'LN:i:{expected}' in rows[name][3:]), rows[name]
        else:
            assert rows[name][2] == sequence, rows[name]
    run(root, 'image', 'graph.gfa', 'graph.svg', '--layoutseed', '42', '--names')
    assert '<svg' in (root/'graph.svg').read_text()
    assert (root/'graph.gfa').read_text() == graph
    # The writer must use biological node length, not the one-character '*'.
    for depth_tag in ('KC', 'RC', 'FC', 'DP'):
        cases = {'normal': 'ACGTA', 'mixed': 'ACGTNNNN', 'allN': 'N'*31,
                 'missing': '*', 'singleN': 'N', 'longN': 'N'*257}
        lines = ['H\tVN:Z:1.0']
        lengths = {name: (43 if seq == '*' else len(seq)) for name, seq in cases.items()}
        for name, seq in cases.items():
            depth = f'{depth_tag}:f:2.5' if depth_tag == 'DP' else f'{depth_tag}:i:{lengths[name]*10}'
            lines.append(f'S\t{name}\t{seq}\tLN:i:{lengths[name]}\t{depth}')
        source = '\n'.join(lines)+'\n'
        path = root/(depth_tag+'.gfa')
        path.write_text(source)
        before = run(root, 'info', path.name)
        for cycle in (1, 2):
            target = root/f'{depth_tag}-{cycle}.gfa'
            run(root, 'reduce', path.name, target.name)
            records = [line.split('\t') for line in target.read_text().splitlines()
                       if line.startswith('S\t')]
            assert len(records) == len(cases), records
            rows = {row[1]: row for row in records}
            assert set(rows) == set(cases), rows
            for name, row in rows.items():
                tags = {part.split(':', 2)[0]: part.split(':', 2)[2] for part in row[3:]}
                assert int(tags['LN']) == lengths[name], (depth_tag, name, row)
                if row[2] != '*':
                    assert row[2] == cases[name] and len(row[2]) == lengths[name], row
                else:
                    assert cases[name] == '*' or set(cases[name]) == {'N'}, row
                assert float(tags[depth_tag]) == (2.5 if depth_tag == 'DP' else lengths[name]*10), row
            assert run(root, 'info', target.name) == before, (depth_tag, cycle)
            path = target
        assert (root/(depth_tag+'.gfa')).read_text() == source
    print('layout PASS: fixed seed identity, zero seed, rejected negative, short/all-N roundtrip; sha256=' +
          hashlib.sha256(first).hexdigest())
    print('GFA export PASS: KC/RC/FC/DP, missing/all-N/mixed/ordinary, two round trips and unchanged statistics')
