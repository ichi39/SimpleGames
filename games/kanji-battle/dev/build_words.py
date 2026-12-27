"""2字の熟語の表 pair-words.txt を作り直す。元は JMdict（EDRDG, CC BY-SA 4.0）。
用意: pip download --no-deps jamdict-data → 中の jamdict.db.xz を展開。使い方: python3 build_words.py jamdict.db
1行 = 1字目 + 「2字目 よみ」の並び（, 区切り）。よみの前の * は、よく使う言葉"""
import sqlite3,re,sys,glob
from paths import *
K={}
for f in glob.glob(GAME+'/data/kdata-g*.js'):
    for m in re.finditer(r'\["(.)",(\d),',open(f,encoding='utf8').read()):K[m[1]]=int(m[2])
c=sqlite3.connect(sys.argv[1]);q=lambda s,*a:c.execute(s,a).fetchall()
OLD={'archaism','obsolete term','obscure term','rare','dated term'};BAD={'vulgar expression or word','derogatory','slang','Internet slang','manga slang','sensitive','rude or X-rated term (not displayed in educational software)'}
sense={};[sense.setdefault(i,{}).setdefault(s,set()) for s,i in q('select ID,idseq from Sense')]
own={s:i for i,d in sense.items() for s in d}
for s,t in q('select sid,text from misc'):sense[own[s]][s].add(t)
pri={};[pri.setdefault(k,set()).add(t) for k,t in q('select kid,text from KJP')]
kpri={k for k,in q('select kid from KNP')}
odd={k for k,t in q('select kid,text from KJI') if 'out-dated' in t or 'irregular' in t}
kana={};[kana.setdefault(i,[]).append((k,t,n)) for k,i,t,n in q('select ID,idseq,text,nokanji from Kana order by ID')]
only={};[only.setdefault(k,set()).add(t) for k,t in q('select kid,text from KNR')]
W={}
for k,i,t in q('select ID,idseq,text from Kanji order by ID'):
    if len(t)!=2 or t[0] not in K or t[1] not in K or k in odd:continue
    S=list(sense[i].values())
    if S[0]&BAD or all(s&OLD for s in S):continue
    r=[(a not in kpri,n,x) for n,(a,x,nk) in enumerate(kana[i]) if not nk and (a not in only or t in only[a])]
    if not r:continue
    p=pri.get(k,set());sc=2*bool(p&{'news1','ichi1','spec1'})+bool(p)
    if t not in W or sc>W[t][0]:W[t]=(sc,min(r)[2])
for n,y in zip('三四五六七八九十百千万',['さん','よ','ご','ろく','なな','はち','きゅう','じゅう','ひゃく','せん','まん']):W.setdefault(n+'人',(1,y+'にん'))   # 数の言葉は辞書に少ない
W.setdefault('大岩',(1,'おおいわ'))
hira=lambda s:''.join(chr(ord(x)-96) if 'ァ'<=x<='ヶ' else x for x in s)
A={}
for t,(s,r) in sorted(W.items()):A.setdefault(t[0],[]).append(t[1]+('*' if s else '')+hira(r))
open(HERE+'/pair-words.txt','w',encoding='utf8').write('\n'.join(a+','.join(l) for a,l in sorted(A.items()))+'\n')
el=[w for w in W if K[w[0]]<7 and K[w[1]]<7];print(len(W),'小学校の字だけ',len(el),'よく使う',sum(W[w][0]>0 for w in el))
for a in '火花山犬口学':print(a,''.join(w[1] for w in W if w[0]==a and K[w[1]]<4),'|',''.join(w[0] for w in W if w[1]==a and K[w[0]]<4))
import collections
for g in range(1,7):
    P=[k for k in K if K[k]<=g];n={k:0 for k in P}
    for w,(s,_) in W.items():
        if s and w[0] in n and w[1] in n:n[w[0]]+=1;n[w[1]]+=1
    z=[k for k in P if not n[k]];print(g,'相手がいない字',len(z),'/',len(P),''.join(z)[:40])
