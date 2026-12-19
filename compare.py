"""Run from io, with ../look/oi at dafb92a and Zig 0.17.1."""
import random,subprocess as sp,ctypes as ct,os,re
from pathlib import Path
sp.run(['make','build/libio.a'],check=True)
src=Path('../look/oi/src')
def func(file,name):
    text=(src/(file+'.zig')).read_text()
    i=text.index('fn '+name+'(')
    return text[i:text.index('\n}',i)+2]+'\n'
code='const std=@import("std"); const util=struct {pub '+func('util','trimSpace')+'};\n'
code+=func('rules','wildcard')+func('Scope','globMatch')
code+=re.search(r'const keep_tokens: i64 = [0-9_]+;', (src/'context.zig').read_text()).group()+' const catalog=struct {const Model=struct{context_window:u32};}; const Kernel=struct{cfg:struct{compact_threshold:i64},out:i64}; const llm=struct{fn outputLimit(k:*const Kernel,_:catalog.Model,_:u32)i64{return k.out;}};\n'
fns={'valid':'validTool','command':'commandMatches','substitution':'hasSubstitution','redirect':'hasFileRedirect','tokens':'tokensOf','keep':'keepBudget','limit':'limit','fits':'fits','wildcard':'globMatch'}
for key,name in fns.items():
    if key!='wildcard':code+=func('context' if key in ['tokens','keep','limit','fits'] else 'rules',name)
    sig,expr,ret={
    'tokens':('n:usize','n','i64'),
    'keep':('a:i64,b:i64','a,b','i64'),
    'fits':('a:i64,b:i64,c:i64','.{.context_window=@intCast(a)},b,c','bool'),
    'limit':('a:i64,b:i64,c:i64','&.{.cfg=.{.compact_threshold=a},.out=c},.{.context_window=@intCast(b)}','i64')
    }.get(key,('a:[*]const u8,n:usize,b:[*]const u8,m:usize','a[0..n],b[0..m]','bool') if key in ['command','wildcard'] else ('a:[*]const u8,n:usize','a[0..n]','bool'))
    code+=f'export fn oi_{key}({sig}) {ret} {{return {name}({expr});}}\n'
Path('build/ref.zig').write_text(code)
sp.run([os.environ.get('ZIG','zig'),'build-lib','-dynamic','-O','ReleaseSmall','build/ref.zig','-femit-bin=build/ref.so'],check=True)
sp.run(['rustc','--crate-type=cdylib','-C','panic=abort','-C','opt-level=s','build/bridge.rs','-o','build/io.so'],check=True)
libs=[ct.CDLL('./build/'+x+'.so') for x in ('ref','io')]
rng=random.Random(310)
alphabet=b"\x0b\x0c\t\r\n /abcdefghijklmnopqrstuvwxyz*-_>><$()&|`'\"\\:*\x00\xff"
def sample():return bytes(rng.choices(alphabet,k=rng.randrange(40)))
for key in fns:
    pair=[getattr(lib,prefix+'_'+key) for lib,prefix in zip(libs,['oi','io'])]
    numeric=key in ('tokens','keep','limit','fits')
    for f in pair:
        f.restype=ct.c_int64 if numeric and key!='fits' else ct.c_bool
        f.argtypes=[ct.c_int64]*dict(tokens=1,keep=2,limit=3,fits=3)[key] if numeric else [ct.c_char_p,ct.c_size_t]*(2 if key in ('command','wildcard') else 1)
    for i in range(20000):
        if numeric:
            args=[rng.choice([0,1,8192,rng.randrange(10**7)]) for _ in f.argtypes]
        else:
            a=sample();b=rng.choice([a,sample(),a+b' arg'])
            if key=='command':a+=rng.choice([b' *',b':*',b'',b':* '])
            args=[a,len(a),b,len(b)][:len(f.argtypes)]
        x,y=[f(*args) for f in pair]
        if x!=y:raise ValueError((key,args,x,y))
    print(key,'20000 matched')
