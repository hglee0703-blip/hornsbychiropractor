# One colour finish for every picture: a little brighter and warmer, with cleaner blacks.
import numpy as np
def grade(a):
    """a: float array 0..1 (sRGB). Returns the same shape."""
    a=np.asarray(a,'f4');l=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
    l=l*np.array([1.20,1.145,1.06],'f4')                         # brighter, slightly warm
    y=(l*np.array([.2126,.7152,.0722],'f4')).sum(-1,keepdims=True)
    s=1.16;l=np.maximum(y+(l-y)*s,0)                             # richer colour
    k=.80;l=np.where(l>k,k+(1-k)*np.tanh((l-k)/(1-k)),l)         # soft shoulder
    g=np.where(l<=.0031308,l*12.92,1.055*np.maximum(l,1e-9)**(1/2.4)-.055)
    c=g-.5;g=.5+c*(1.10-.25*c*c)                                 # gentle S-curve
    return np.clip(g,0,1)
if __name__=='__main__':
    import sys;from PIL import Image
    for n in sys.argv[1:]:
        from paths import D;p=D+'out/';a=np.asarray(Image.open(p+n+'.png').convert('RGB'),'f4')/255
        Image.fromarray((grade(a)*255+.5).astype('u1')).save(p+'g_'+n+'.png')
