"""ゲームが保存する記録が、同期サーバーの検査（../server/src/shape.js）を通るか。
ゲームの写しの保存のところに検査をはさみ、ほかのテストを流して、断られた場所を集める。引数で流すテストをしぼれる。
Chromium の場所を変えるときは、環境変数 CHROMIUM"""
import glob,http.server,json,os,re,shutil,subprocess,sys,threading
from concurrent.futures import ThreadPoolExecutor
from paths import *
T=OUT+'/sync';shutil.rmtree(T,ignore_errors=True);os.makedirs(T+'/dev')
shutil.copytree(GAME+'/data',T+'/data')
for f in glob.glob(HERE+'/*.*'):shutil.copy(f,T+'/dev')
ONLY_TEST={'data.old','data.dig.pgs','data.dig.vq','ink pv2'}   # テストと確認用ページだけが足す項目。ゲームは保存しない
bad={};seen=[0]
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(s):
        o=json.loads(s.rfile.read(int(s.headers['Content-Length'])));s.send_response(204);s.end_headers()
        if o['e'] in ONLY_TEST:pass
        elif o['e']:bad.setdefault(o['e'],o['v'])
        else:seen[0]+=1
    def log_message(*a):pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=S.serve_forever,daemon=True).start()
JS="const SYNC=(()=>{"+re.sub(r'^export ','',open(GAME+'/server/src/shape.js').read(),flags=re.M)+""";let n=0;const did=new Set(),send=o=>navigator.sendBeacon('http://127.0.0.1:%d/',JSON.stringify(o));
 const go=(e,v)=>{if(e?!did.has(e):!(n++%%20)){did.add(e);send({e,v:String(JSON.stringify(v)).slice(0,200)})}};
 return{c:()=>DB.chars.forEach(ch=>{if(!ch)return;const{sid,from,srev,...d}=JSON.parse(JSON.stringify(ch)),e=checkSave({base:0,op:'12345678',fmt:DB_VER,wrote:0,data:d});go(e,e&&e.split('.').slice(1).reduce((a,k)=>a&&!/[*?\\]]/.test(k)?a[k]:a,d))}),i:o=>{const e=checkInk(JSON.parse(JSON.stringify(o)));go(e&&'ink '+e,'')}}})();
"""%S.server_port
s=plain(open(GAME+'/index.html').read())
for a,b in (('function save(){',JS+'function save(){sidAll();SYNC.c();'),('function inkSave(ch){const o=inkOf(ch),k=INK_KEY+ch.iid;','function inkSave(ch){const o=inkOf(ch),k=INK_KEY+ch.iid;SYNC.i(o);')):
    assert s.count(a)==1,a+' が見つからない';s=s.replace(a,b)
open(T+'/index.html','w').write(s)
if os.environ.get('CHROMIUM'):
    for f in glob.glob(T+'/dev/*.py'):
        t=open(f).read();open(f,'w').write(t.replace('chromium.launch(','chromium.launch(executable_path=%r,'%os.environ['CHROMIUM']))
subprocess.run([sys.executable,T+'/dev/build_preview.py'],check=True,stdout=subprocess.DEVNULL)
L=sys.argv[1:] or 'first_play tutorial menu all_jobs diary dig_record hub nushi recap long own_ink ending layer2 layer3 layer4 layer5 layer6 dig'.split()
def one(n):
    try:return n,subprocess.run([sys.executable,f'{T}/dev/test_{n}.py'],capture_output=True,timeout=600,cwd=T+'/dev').returncode
    except subprocess.TimeoutExpired:return n,'時間切れ'
with ThreadPoolExecutor(5) as p:R=list(p.map(one,L))
print('流したテスト',*[f'{n}:{r}' for n,r in R]);print('通った記録（20回に1回だけ数える）',seen[0])
for e,v in sorted(bad.items()):print('断られた',e,v)
sys.exit(bool(bad) or not seen[0] or any(r for _,r in R))
