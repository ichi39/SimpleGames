"""テストを全部流す。名前をしぼれる（例: python3 run_all.py layer3 ending）"""
import glob,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from paths import *
subprocess.run([sys.executable,HERE+'/build_preview.py'],check=True)
def one(f):
    n=os.path.basename(f)[5:-3]
    try:r=subprocess.run([sys.executable,f],capture_output=True,text=True,timeout=600,cwd=HERE);t=r.stdout+r.stderr
    except subprocess.TimeoutExpired as x:return n,False,'時間切れ'
    # どのテストも、画面で起きたエラーの一覧を最後に出す。空（[]）なら合格
    ok=r.returncode==0 and bool(re.search(r'\[\]\s*$',t,re.M));open(OUT+'/'+n+'.log','w').write(t);return n,ok,'' if ok else t.strip().split('\n')[-1][:200]
L=[f for f in sorted(glob.glob(HERE+'/test_*.py')) if len(sys.argv)<2 or any(a in f for a in sys.argv[1:])]
with ThreadPoolExecutor(2) as p:R=list(p.map(one,L))
for n,ok,m in R:print('OK ' if ok else 'NG ',n,m)
sys.exit(not all(r[1] for r in R))
