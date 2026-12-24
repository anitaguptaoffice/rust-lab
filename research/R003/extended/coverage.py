"""Join both research passes against the frozen 500-formula sample."""
from collections import Counter
import csv
from pathlib import Path

ROOT = Path(__file__).parent


def records(path):
    with path.open() as f:
        return {r['name']: r for r in csv.DictReader(f)}


pool = records(ROOT.parent / 'pool.csv')
initial = set(records(ROOT.parent / 'search.csv')) & pool.keys()
extended = records(ROOT / 'search.csv')
rows = {}
for line in (ROOT / 'filters.txt').read_text().splitlines():
    if not line or line.startswith('#'):
        continue
    group, *names = line.split()
    for n in names:
        assert n not in rows and n not in extended
        rows[n] = ['filter', group, pool[n]['homepage'], 'See category definitions']
for line in (ROOT / 'decisions.txt').read_text().splitlines():
    if not line or line.startswith('#'):
        continue
    names, *decision = line.split('|')
    for n in names.split():
        assert n in extended and n not in rows and len(decision) == 3
        rows[n] = ['paired', *decision]
assert len(pool) == 500 and len(initial) == 47
assert set(extended) <= rows.keys() and rows.keys() == pool.keys() - initial
with (ROOT / 'coverage.csv').open('w', newline='') as out:
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['name', 'pass', 'decision', 'reference', 'note'])
    for n in pool:
        if n in rows:
            writer.writerow([n, *rows[n]])
print(Counter(x[1] for x in rows.values()))
