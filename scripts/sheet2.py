"""撮影した画像を4列の一覧にする"""
from PIL import Image
import glob, sys
f = [p for p in sorted(glob.glob('shots/*.png')) if len(sys.argv) < 2 or any(k in p for k in sys.argv[1:])]; H = 0; ims = []
for p in f:
    im = Image.open(p).convert('RGB'); im = im.crop((0, int(im.height*.09), im.width, int(im.height*.72))); ims.append(im.resize((488, int(488*im.height/im.width))))
h = ims[0].height+4; W = Image.new('RGB', (4*490, h*((len(f)+3)//4)))
for i, im in enumerate(ims): print(i, f[i]); W.paste(im, (i % 4*490, i//4*h))
W.save('shots/sheet.jpg', quality=90)
