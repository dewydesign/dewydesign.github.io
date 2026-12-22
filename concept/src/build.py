import base64
s=open('src.html').read().replace('__GLB__',base64.b64encode(open('turtle.glb','rb').read()).decode())
open('../game.html','w').write(s)
