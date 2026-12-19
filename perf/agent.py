import os,random,subprocess,tempfile,time,json,itertools,hashlib
from pathlib import Path
bins=[Path(p).resolve() for p in ['../look/oi/zig-out/bin/oi','zig-out/bin/io','../look/control/zig-out/bin/oi']]
rng=random.Random(826+int(os.getenv('REPEAT','0')))
os.sched_setaffinity(0,{2+int(os.getenv('REPEAT','0'))})
print([hashlib.sha256(b.read_bytes()).hexdigest() for b in bins],flush=True)
def run(i,key):
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        for sub in ['home','tmp','work','conf/oi']:(d/sub).mkdir(parents=True)
        w=d/'work'
        env=dict(PATH=os.environ['PATH'],HOME=str(d/'home'),TMPDIR=str(d/'tmp'),XDG_CONFIG_HOME=str(d/'conf'),OI_OFFLINE='1',OI_MOCK_SCRIPT=str(d/'mock'),OI_DB=str(d/'db'),OI_MOCK_RECORD=str(d/'rec'))
        steps=[]
        if key=='rules':
            (d/'conf/oi/config.json').write_text(json.dumps({'permissions':{'deny':[f'mcp__srv{j}__*' for j in range(1000)]}}))
        n=8 if key in ['read8','rules'] else 1
        for j in range(n):
            (w/f'f{j}').write_text(f'fixture-{j}-verified\n'+'abcd '*200+'\n')
            steps.append(dict(tool='read',input=dict(path=f'f{j}')))
        if key=='edit':
            steps.append(dict(tool='edit',input=dict(path='f0',old_string='fixture-0-verified',new_string='updated')))
        (d/'mock').write_text(''.join(json.dumps(s)+'\n' for s in steps+[dict(text='matched')]))
        args=['--version'] if key=='version' else ['--yolo','-p','Process the fixtures']
        t=time.perf_counter_ns()
        p=subprocess.run([bins[i],*args],cwd=w,env=env,capture_output=True,timeout=10)
        ms=(time.perf_counter_ns()-t)/1e6
        if p.returncode:raise RuntimeError(p.stderr[:500])
        if key!='version':
            assert p.stdout.strip()==b'matched'
            rec=(d/'rec').read_text().splitlines()
            assert len(rec)==len(steps)+1 and all(f'fixture-{j}-verified' in rec[-1] for j in range(n)),(key,p.stderr[:400])
            if key=='edit':assert (w/'f0').read_text().startswith('updated')
        return ms
with open('perf/agent'+os.getenv('REPEAT','')+'.jsonl','w') as f:
    for block in range(11):
        tasks=['version','read','edit','read8','rules']
        rng.shuffle(tasks)
        for key in tasks:
            orders=list(itertools.permutations(range(3)))
            rng.shuffle(orders)
            for order in orders:
                row=[0]*3
                for i in order:row[i]=run(i,key)
                if block:print(json.dumps([block,key,order,row]),file=f,flush=True)
        print(block,flush=True)
