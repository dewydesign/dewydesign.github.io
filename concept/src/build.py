# src.html 의 __이름__ 자리에 모델과 그림을 넣어 한 파일짜리 게임을 만든다
import base64,re,sys
F={'GLB':'turtle.glb','FOES':'foes.glb','PRETTY':'pretty.glb','TCOL':'turtle_color.jpg','TNOR':'turtle_normal.jpg','SCOL':'sand_color.jpg','SNOR':'sand_normal.jpg',**{f'BG{i}':f'bg{i}.jpg' for i in range(4)}}
s=open('src.html').read()
for k,f in F.items():s=s.replace(f'__{k}__',base64.b64encode(open(f,'rb').read()).decode())
assert not re.search(r"'__[A-Z0-9]+__'",s)
open(sys.argv[1] if len(sys.argv)>1 else '../game.html','w').write(s)
