# Posters, door film and labels drawn for the scene.
from PIL import Image, ImageDraw, ImageFont
import numpy as np, math
from paths import *;D+='tex/';I='/usr/share/fonts/opentype/inter/'
F=lambda n,s:ImageFont.truetype(I+f'Inter-{n}.otf',s)
def center(d,xy,t,f,c): d.text(xy,t,font=f,fill=c,anchor='mm')
def save(im,n): im.convert('RGB').save(D+n+'.png')
# Shop window posters: only the shop's own name, a picture, or plain words
im=Image.new('RGB',(760,1060),'#f2c230');d=ImageDraw.Draw(im);d.rectangle([0,0,760,330],fill='#1f4f8f');center(d,(380,120),'HORNSBY',F('Black',118),'#ffffff');center(d,(380,240),'INDIAN BAZAAR',F('Bold',82),'#ffd24a')
for i,c in enumerate(['#b8461e','#d9a441','#6b3f1d','#8c9a2f','#c22f22','#e8c98a','#d07a1e','#7a2a1c','#a9b04a']): x=130+(i%3)*250;y=445+(i//3)*210;d.ellipse([x-96,y-80,x+96,y+80],fill='#efe6d2');d.ellipse([x-79,y-64,x+79,y+64],fill=c)
d.rectangle([0,1010,760,1060],fill='#1f4f8f');save(im,'p_bazaar')
im=Image.new('RGB',(640,860),'#fbfbf8');d=ImageDraw.Draw(im)
for i,(t,s) in enumerate([('E',250),('F P',170),('T O Z',120),('L P E D',88),('P E C F D',62),('E D F C Z P',44)]): center(d,(320,[150,340,470,580,665,735][i]),t,F('Bold',s),'#15181b')
save(im,'p_chart')
im=Image.new('RGB',(560,300),'#c8202a');d=ImageDraw.Draw(im);d.rounded_rectangle([16,16,544,284],22,outline='#ffffff',width=9);center(d,(280,152),'OPEN',F('Black',150),'#ffffff');save(im,'p_open')
im=Image.new('RGB',(600,820),'#17191b');d=ImageDraw.Draw(im);center(d,(300,120),'the momos',F('Bold',90),'#f3efe4');d.ellipse([75,250,525,700],fill='#ece6d8');d.ellipse([105,280,495,670],outline='#d9d0bb',width=6)
for a in range(7): x=300+128*math.cos(a*.9);y=475+128*math.sin(a*.9);d.ellipse([x-60,y-48,x+60,y+48],fill='#f7f0df',outline='#cdbd9a',width=5);d.arc([x-30,y-28,x+30,y+22],200,340,fill='#cdbd9a',width=5)
save(im,'p_momos')
# Clinic door film: white frost with the clinic logo
logo=Image.open(SITE+'assets/hornsby-logo-cropped.png').convert('RGBA');W,H=1700,1471;film=Image.new('RGB',(W,H),'#ffffff');w=int(W*.80);l=logo.resize((w,int(w*logo.height/logo.width)),Image.LANCZOS);a=Image.new('RGBA',l.size,'white');a.alpha_composite(l);film.paste(a.convert('RGB'),((W-w)//2,(H-l.height)//2-10));save(film,'film_logo')
g=np.asarray(film.convert('L')).astype('f4');print('logo film',film.size,'white share',float((g>250).mean()))
im=Image.new('RGB',(150,560),'#e9eaea');d=ImageDraw.Draw(im)
for i,c in enumerate('PULL'): center(d,(75,90+i*127),c,F('SemiBold',104),'#15171a')
save(im,'pull')
# Guide badges drawn large, so their edges stay clean
def bd(n,col,strokes):
    S=4;im=Image.new('RGB',(256*S*2,256*S*2),col);d=ImageDraw.Draw(im);k=S*2
    for P in strokes:
        P=[(a*k,b*k) for a,b in P]
        for a,b in zip(P[:-1],P[1:]): d.line([a,b],fill='#ffffff',width=30*k)
        for x,y in P: d.ellipse([x-15*k,y-15*k,x+15*k,y+15*k],fill='#ffffff')
    im.resize((1024,1024),Image.LANCZOS).save(D+n+'.png')
bd('bd_no','#c8201a',[[(84,84),(172,172)],[(172,84),(84,172)]]);bd('bd_yes','#1f9a3c',[[(74,132),(112,170),(184,90)]])
