from PIL import Image
for i in range(4):
    f=f'B{i}.png'
    m=Image.open(f).convert('RGB')
    m.save(f'bg{i}.jpg',quality=84,optimize=True,progressive=True)
