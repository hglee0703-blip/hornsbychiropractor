# encode.py LEG(1-7) [crf] : colour-finish the film frames of a walk and write walk-N.mp4 and walk-N-square.mp4
import sys,os,subprocess,glob,numpy as np,cv2;from grade import grade
from paths import *;O=os.environ.get('OUT',D+'final/');os.makedirs(O,exist_ok=True);n=int(sys.argv[1]);crf=sys.argv[2] if len(sys.argv)>2 else '25';cv2.setNumThreads(1)
F=sorted(glob.glob(D+f'film/{"abcdefg"[n-1]}/[0-9]*.png'));print('walk',n,'frames',len(F))
def enc(name,w,h):
    return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','30','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-preset',os.environ.get('PRESET','veryslow'),'-crf',crf,'-profile:v','high','-g','300','-x264-params','aq-mode=3','-colorspace','bt709','-color_primaries','bt709','-color_trc','iec61966-2-1','-color_range','tv','-movflags','+faststart',O+name+'.mp4'],stdin=subprocess.PIPE)
a,b=enc(f'walk-{n}',1080,720),enc(f'walk-{n}-square',720,720)
for f in F:
    im=cv2.imread(f);g=(grade(im[...,::-1].astype('f4')/255)*255+.5).astype('u1')[...,::-1];a.stdin.write(np.ascontiguousarray(g).tobytes());b.stdin.write(np.ascontiguousarray(g[:,180:900]).tobytes())
for p in (a,b): p.stdin.close();p.wait()
for s in ('','-square'): f=O+f'walk-{n}{s}.mp4';print(os.path.basename(f),round(os.path.getsize(f)/1024),'KB')
