from pathlib import Path
import collections,json,statistics
def load(*files):
    data=collections.defaultdict(list)
    for name in files:
        for line in Path('perf/'+name+'.jsonl').read_text().splitlines():
            _,key,_,row=json.loads(line)
            data[key].append(row)
    for key,rows in data.items():
        assert len(rows)==60*len(files)
        data[key]=[statistics.median(c) for c in zip(*rows)]
    return data
for files in [('kernel','kernel1'),('agent','agent1'),('fast',)]:
    for key,(a,b,*rest) in sorted(load(*files).items()):
        print(key,round(a,3),round(b,3),round(a/b,2),round(100*(b/a-1),1),rest)
