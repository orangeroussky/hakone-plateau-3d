from PIL import Image;import glob
f=sorted(glob.glob('shots/*.png'));W=Image.new('RGB',(5*400,((len(f)+4)//5)*888))
for i,p in enumerate(f): print(i,p); W.paste(Image.open(p).convert('RGB').resize((400,888)),(i%5*400,i//5*888))
W.save('shots/sheet.jpg',quality=88)
