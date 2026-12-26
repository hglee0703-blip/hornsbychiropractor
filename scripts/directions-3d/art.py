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
# ---- Around the fountain: plain names on the neighbours' signs, and patterned street banners
def sign(n,w,h,bg,parts):
    im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
    for t,x,y,f,s,c in parts: center(d,(x,y),t,F(f,s),c)
    save(im,n)
RED,INK='#d0142c','#15181b'
sign('w_stg',1500,300,'#f6f6f4',[('st.george',750,138,'Bold',190,RED)]);sign('w_branch',1700,300,RED,[('Hornsby Branch',850,146,'Bold',120,'#ffffff')])
sign('w_square',800,800,'#f4f4f1',[('st.george',400,400,'Bold',142,RED)])
im=Image.new('RGB',(1100,300),'#f4f4f1');d=ImageDraw.Draw(im);d.polygon([(0,0),(500,0),(380,300),(0,300)],fill=RED);center(d,(205,148),'ATM',F('Bold',130),'#ffffff');center(d,(760,146),'st.george',F('Bold',112),RED);save(im,'w_atm')
sign('w_anz',1600,300,'#1787bd',[('ANZ',300,146,'Black',150,'#ffffff')]);sign('w_news',1800,300,'#f3f1ea',[('HORNSBY NEWSAGENCY',900,146,'Bold',132,'#1d3a66')]);sign('w_food',1500,760,'#22262a',[('RESTAURANTS',750,300,'Bold',180,'#f2f0ea'),('THIS WAY',750,500,'SemiBold',130,'#cfc9ba')]);sign('w_event',1900,340,'#a81420',[('EVENT CINEMAS',950,168,'Black',190,'#ffffff')])
rng=np.random.default_rng(21);S=2
im=Image.new('RGB',(1500,760),'#bfe0d6');d=ImageDraw.Draw(im)
for i in range(6):
    for j in range(3): x=125+i*250;y=127+j*253;r=74;d.ellipse([x-r,y-r,x+r,y+r],outline=['#3f6f86','#ffffff','#6d98a0'][(i+j)%3],width=[10,46,22][(i*2+j)%3])
save(im,'w_mint')
def leaves(n,bg,fg,kind):
    im=Image.new('RGB',(400*S,1840*S),bg);d=ImageDraw.Draw(im)
    if kind=='fern':
        for i in range(17):
            y=1760-i*102;L=(150-i*4)*1.0
            for s in (-1,1):
                P=[(200,y)];a=math.radians(52);k=12
                for q in range(1,k+1): t=q/k;w=22*math.sin(math.pi*t);P.append((200+s*(L*t*math.sin(a)-w*math.cos(a)*.6),y-L*1.35*t*math.cos(a)-w))
                for q in range(k-1,0,-1): t=q/k;w=16*math.sin(math.pi*t);P.append((200+s*(L*t*math.sin(a)+w*math.cos(a)*.6),y-L*1.35*t*math.cos(a)+w))
                d.polygon([(x*S,q*S) for x,q in P],fill=fg)
        d.line([200*S,1800*S,200*S,60*S],fill=fg,width=9*S)
    elif kind=='wave':
        for i in range(12):
            y=90+i*150;P=[(x,y+34*math.sin(x/400*2*math.pi*1.5)) for x in range(-10,411,10)];d.line([(x*S,q*S) for x,q in P],fill=fg,width=64*S,joint='curve')
    else:
        for i in range(24): x=60+(i%3)*140+(i//3%2)*50;y=110+(i//3)*225;r=56+22*rng.random();d.ellipse([(x-r)*S,(y-r*1.15)*S,(x+r)*S,(y+r*1.15)*S],fill=fg);d.line([x*S,y*S,x*S,(y+130)*S],fill=fg,width=7*S)
    im.resize((400,1840),Image.LANCZOS).convert('RGB').save(D+n+'.png')
leaves('w_ban1','#17191b','#f3f2ec','fern');leaves('w_ban2','#f3f2ec','#17191b','dots');leaves('w_ban3','#17191b','#f3f2ec','wave');leaves('w_lamp','#1f6f74','#e6f0e4','fern')
