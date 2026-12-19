from statistics import median
import json,random,collections,math
from pathlib import Path
rng=random.Random(222)
for test in ('agent','kernel'):
    data=collections.defaultdict(list)
    for line in Path('perf/'+test+'.jsonl').read_text().splitlines():
        block,key,order,row=json.loads(line)
        data[key].append(row)
    for key,rows in sorted(data.items()):
        assert len(rows)==60
        def delta(i):
            ratios=[r[1]/r[i] for r in rows]
            blocks=[ratios[j:j+6] for j in range(0,60,6)]
            samples=sorted(median(sum(rng.choices(blocks,k=10),[])) for _ in range(10000))
            return '%.2f [%.2f,%.2f]'%tuple((x-1)*100 for x in [median(ratios),samples[250],samples[9749]])
        print(key, ' '.join('%.3f/%.3f'%(median(v),sorted(v)[56]) for v in zip(*rows)),delta(0),delta(2) if test=='agent' else '')
