def SKYMIX(nt,sky,bg):
    z=np.load(D+'tex/clouds.npz');L_,A_,C_=[z[k].astype('f4') for k in ('L','Am','Al')];el=z['el'];HH,WW=1024,3072
    v=(np.arange(HH)+.5)/HH*np.pi/2;row=np.interp(v,el,np.arange(len(el)));r0=np.floor(row).astype(int);r1=np.minimum(r0+1,len(el)-1);f=(row-r0)[:,None]
    up=(v<=el[-1])[:,None];low=np.clip(v/np.radians(2.2),0,1)[:,None]
    pick=lambda a:(a[r0]*(1-f)+a[r1]*f)*up*low
    az=-((np.arange(WW)+.5)/WW-.5)*2*np.pi+math.radians(SKYROT);col=((az/(2*np.pi))%1.0*WW).astype(int)%WW
    buf=np.zeros((HH*2,WW,4),'f4');buf[HH:,:,0]=pick(L_)[:,col];buf[HH:,:,1]=pick(A_)[:,col];buf[HH:,:,2]=pick(C_)[:,col];buf[...,3]=1
    im=bpy.data.images.new('clouds',WW,HH*2,alpha=False,float_buffer=True);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(buf.ravel());im.pack()
    N=nt.nodes;e=N.new('ShaderNodeTexEnvironment');e.image=im;s=N.new('ShaderNodeSeparateColor');nt.links.new(e.outputs[0],s.inputs[0])
    def vm(op,a,b=None,sc_=None):
        x=N.new('ShaderNodeVectorMath');x.operation=op
        for i,q in ((0,a),(1,b)):
            if q is None: continue
            if isinstance(q,bpy.types.NodeSocket): nt.links.new(q,x.inputs[i])
            else: x.inputs[i].default_value=q
        if sc_ is not None: 
            if isinstance(sc_,bpy.types.NodeSocket): nt.links.new(sc_,x.inputs[3])
            else: x.inputs[3].default_value=sc_
        return x.outputs[0]
    base=vm('SCALE',vm('MULTIPLY',sky.outputs[0],SKYTINT),None,SKYPOWER);inv=N.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1.;nt.links.new(s.outputs[2],inv.inputs[1])
    lit=vm('SCALE',(1.0,.93,.84),None,s.outputs[0]);amb=vm('SCALE',(.34,.41,.52),None,s.outputs[1]);c=vm('ADD',vm('SCALE',base,None,inv.outputs[0]),vm('SCALE',vm('ADD',lit,amb),None,CLOUDPOWER))
    nt.links.new(c,bg.inputs[0]);bg.inputs[1].default_value=1.
SKYROT,SKYPOWER,SKYTINT,CLOUDPOWER=318.,.19,(.82,.94,1.09),1.6
