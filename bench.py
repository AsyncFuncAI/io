import os,subprocess as sp,tempfile,time,statistics,random,json
from pathlib import Path
bins=[Path('../look/oi/zig-out/bin/oi').resolve(),Path('zig-out/bin/io').resolve(),Path('../look/control/zig-out/bin/oi').resolve()]
rng=random.Random(44)
with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    env=dict(PATH=os.environ['PATH'],HOME=td,OI_OFFLINE='1',OI_MOCK_SCRIPT=str(d/'mock.jsonl'),OI_DB=str(d/'db'))
    (d/'mock.jsonl').write_text('{"tool":"read","input":{"path":"fixture"}}\n{"text":"matched"}\n')
    (d/'fixture').write_text('example')
    print('bytes',[b.stat().st_size for b in bins])
    for args in [['--version'],['--yolo','-p','read fixture']]:
        times=[[],[],[]]
        for j in range(33):
            for i in rng.sample([0,1,2],3):
                start=time.perf_counter_ns()
                proc=sp.run([bins[i],*args],cwd=d,env=env,capture_output=True,timeout=10)
                elapsed=(time.perf_counter_ns()-start)/1e6
                if proc.returncode or (len(args)>1 and proc.stdout.strip()!=b'matched'):raise RuntimeError(proc)
                if j>=2:times[i].append(elapsed)
        print(args,[(round(statistics.median(t),3),round(sorted(t)[29],3)) for t in times])
        (Path('build')/(args[0]+'.json')).write_text(json.dumps(times))
