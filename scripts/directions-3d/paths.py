# Where things are, and the shapes of the first 3D version of the walk that everything else builds on.
import json,lzma,os
import numpy as np
__all__=['HERE','SITE','D','world','floats']
HERE=os.path.dirname(os.path.abspath(__file__))+'/'
SITE=os.path.abspath(HERE+'../..')+'/'                             # the website
D=os.path.abspath(os.environ.get('WORK',HERE+'work'))+'/'           # everything the scripts make: large, not kept in git
for _n in ('tex','stills','keys','fin','out','final'): os.makedirs(D+_n,exist_ok=True)
def world(): return json.load(lzma.open(HERE+'data/world.json.xz','rt'))
def floats(): return np.frombuffer(lzma.open(HERE+'data/world.bin.xz').read(),'f4').copy()
