"""確認用ページを作る: データも1つにまとめ、場面へとぶボタン（preview-tools.html）を足した out/preview.html"""
import re
from paths import *
s=plain(open(GAME+'/index.html',encoding='utf8').read())
s=re.sub(r'<script src="(data/kdata-g\d\.js)\?v=\w+"></script>',lambda m:'<script>'+open(GAME+'/'+m[1],encoding='utf8').read()+'</script>',s)
s=s.replace('<title>かんじほりびと</title>','<title>かんじほりびと かくにん用</title>',1).replace(',viewport-fit=cover','',1)
i=s.rindex('</body>');open(OUT+'/preview.html','w',encoding='utf8').write(s[:i]+open(HERE+'/preview-tools.html',encoding='utf8').read()+s[i:])
print(OUT+'/preview.html')
