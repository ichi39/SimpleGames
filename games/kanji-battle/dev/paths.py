import os
HERE=os.path.dirname(os.path.abspath(__file__));GAME=os.path.dirname(HERE);OUT=HERE+'/out'   # OUT は git に入れない
U='file://'+GAME+'/index.html';PREVIEW='file://'+OUT+'/preview.html'
for d in ['','/l2','/l3','/l4','/l5','/l6','/l7','/story/x']:os.makedirs(OUT+d,exist_ok=True)
