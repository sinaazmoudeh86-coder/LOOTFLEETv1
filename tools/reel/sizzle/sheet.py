from PIL import Image,ImageDraw
import glob
S=['horde','auto','cards','boss','copilot','siege','fleet','loot','galaxy']
c=Image.new('RGB',(9*222,484));
for i,s in enumerate(S):
    f=sorted(glob.glob(f'f/phone/{s}/*.jpg'))
    if f:c.paste(Image.open(f[int(len(f)*.8)]).resize((220,477)),(i*222,0));ImageDraw.Draw(c).text((i*222+5,5),s,fill='yellow')
c.save('cs1.png')
c=Image.new('RGB',(3*640,3*362))
for i,s in enumerate(S):
    f=sorted(glob.glob(f'f/wide/{s}/*.jpg'))
    if f:c.paste(Image.open(f[int(len(f)*.8)]).resize((638,359)),(i%3*640,i//3*362));ImageDraw.Draw(c).text((i%3*640+5,i//3*362+5),s,fill='yellow')
c.save('cs2.png')
