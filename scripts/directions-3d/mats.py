# Surface materials, all procedural or drawn by textures.py. World position drives every pattern, so walls line up.
import bpy
from paths import *
def lin(h,a=1.):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(a,)
class G:
    """Small helper for wiring shader nodes."""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.out=s.n('ShaderNodeOutputMaterial');s._pos=None
    def n(s,kind,ins=None,**kw):
        x=s.t.nodes.new(kind)
        for k,v in kw.items(): setattr(x,k,v)
        for k,v in (ins or {}).items(): s.put(x.inputs[k],v)
        return x
    def put(s,sock,v):
        if v is None: return
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,sock)
        elif isinstance(v,bpy.types.Node): s.t.links.new(v.outputs[0],sock)
        else:
            if sock.type=='RGBA' and len(v)==3: v=tuple(v)+(1,)
            if sock.type=='VECTOR' and hasattr(v,'__len__') and len(v)==4: v=tuple(v)[:3]
            sock.default_value=v
    @property
    def pos(s):
        if s._pos is None: s._pos=s.n('ShaderNodeNewGeometry').outputs['Position']
        return s._pos
    def m_(s,op,a,b=None,c=None,clamp=False):
        x=s.n('ShaderNodeMath',operation=op,use_clamp=clamp);s.put(x.inputs[0],a)
        if b is not None: s.put(x.inputs[1],b)
        if c is not None: s.put(x.inputs[2],c)
        return x.outputs[0]
    def scale(s,v,xyz,off=(0,0,0)): return s.n('ShaderNodeMapping',{'Vector':v,'Scale':xyz,'Location':off}).outputs[0]
    def noise(s,sc,detail=4,rough=.55,vec=None,dist=0): return s.n('ShaderNodeTexNoise',{'Vector':vec if vec is not None else s.pos,'Scale':sc,'Detail':detail,'Roughness':rough,'Distortion':dist}).outputs[0]
    def ramp(s,f,a,b,lo=0.,hi=1.): return s.n('ShaderNodeMapRange',{'Value':f,'From Min':a,'From Max':b,'To Min':lo,'To Max':hi},interpolation_type='SMOOTHSTEP').outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode);s.put(x.inputs[0],f);s.put(x.inputs[6],a);s.put(x.inputs[7],b);return x.outputs[2]
    def tone(s,col,f):  # multiply a colour by a number
        return s.n('ShaderNodeVectorMath',{0:col,3:f},operation='SCALE').outputs[0]
    def bump(s,h,dist,strength=1.,normal=None): return s.n('ShaderNodeBump',{'Height':h,'Distance':dist,'Strength':strength,'Normal':normal}).outputs[0]
    def bevel(s,r,samples=3): return s.n('ShaderNodeBevel',{'Radius':r},samples=samples).outputs[0]
    def image(s,file,size=None,box=True,color=True,vec=None,uv=False,rot=0,ext='REPEAT'):
        im=bpy.data.images.load(D+'tex/'+file,check_existing=True);im.colorspace_settings.name='sRGB' if color else 'Non-Color'
        x=s.n('ShaderNodeTexImage',image=im,extension=ext)
        if uv: s.put(x.inputs[0],s.n('ShaderNodeUVMap').outputs[0])
        else:
            x.projection='BOX' if box else 'FLAT';x.projection_blend=.0
            s.put(x.inputs[0],s.n('ShaderNodeMapping',{'Vector':vec if vec is not None else s.pos,'Scale':(1/size,)*3,'Rotation':(0,0,rot)}).outputs[0])
        return x.outputs[0]
    def pbr(s,col,rough=.5,normal=None,metal=0.,spec=.5,**more):
        p=s.n('ShaderNodeBsdfPrincipled');s.put(p.inputs['Base Color'],col);s.put(p.inputs['Roughness'],rough);s.put(p.inputs['Metallic'],metal);s.put(p.inputs['Specular IOR Level'],spec);s.put(p.inputs['Normal'],normal)
        for k,v in more.items(): s.put(p.inputs[k.replace('_',' ')],v)
        return p.outputs[0]
    def done(s,shader): s.put(s.out.inputs['Surface'],shader);return s.m
    def z(s): return s.n('ShaderNodeSeparateXYZ',{0:s.pos}).outputs[2]
    def xyz(s): return s.n('ShaderNodeSeparateXYZ',{0:s.pos}).outputs

def wall(name,hexcol,bump=.0016,streak=.22,base=.35,rough=.86,bev=.012):
    g=G(name);c=lin(hexcol);big=g.noise(.35,5,.6);mid=g.noise(2.2,6,.65)
    col=g.tone(c,g.ramp(big,.25,.75,.90,1.07));col=g.tone(col,g.ramp(mid,.2,.8,.95,1.04))
    run=g.noise(1,5,.7,g.scale(g.pos,(4.2,4.2,.32)));col=g.mix(g.m_('MULTIPLY',g.ramp(run,.56,.78),streak),col,g.mix(1.,col,(.42,.36,.30),'MULTIPLY'))
    low=g.m_('MULTIPLY',g.ramp(g.z(),0.,.55,1.,0.),g.ramp(g.noise(3.2,5,.7),.3,.75));col=g.mix(g.m_('MULTIPLY',low,base),col,(.10,.085,.07))
    h=g.m_('ADD',g.noise(95,3,.6),g.m_('MULTIPLY',g.noise(9,3,.5),1.4))
    return g.done(g.pbr(col,g.ramp(mid,.2,.8,rough-.06,rough+.06),g.bump(h,bump,1.,g.bevel(bev)),spec=.35))
def metal(name,hexcol,rough=.38,metallic=0.,var=.06,bev=.006,coat=0.,dirt=.10):
    g=G(name);c=lin(hexcol);n=g.noise(3.5,6,.65);col=g.tone(c,g.ramp(n,.2,.8,1-var,1+var))
    col=g.mix(g.m_('MULTIPLY',g.ramp(g.noise(1.6,6,.7,g.scale(g.pos,(3,3,.5))),.55,.8),dirt),col,(.09,.08,.07)) if dirt else col
    return g.done(g.pbr(col,g.ramp(g.noise(14,5,.7),.25,.8,rough-.08*(dirt>0),rough+.12*(dirt>0)),g.bevel(bev) if bev else None,metallic,Coat_Weight=coat,Coat_Roughness=.06))
def paved(name,file,size,rough=.78,stain=.5,rot=0.,bump=.0062,tint=None,wet=0.):
    g=G(name);col=g.image(file+'_c.png',size,rot=rot);h=g.image(file+'_h.png',size,color=False,rot=rot)
    if tint: col=g.mix(1.,col,tint,'MULTIPLY')
    big=g.noise(.32,6,.62);col=g.tone(col,g.ramp(big,.25,.75,1-.24*stain,1+.12*stain));mid=g.noise(1.7,7,.7);col=g.tone(col,g.ramp(mid,.3,.75,1+.05*stain,1-.20*stain))
    v=g.n('ShaderNodeTexVoronoi',{'Vector':g.pos,'Scale':2.1,'Randomness':1.});gum=g.ramp(v.outputs['Distance'],.030,.042,1.,0.);keep=g.ramp(g.n('ShaderNodeSeparateColor',{0:v.outputs['Color']}).outputs[0],.62,.64)
    col=g.mix(g.m_('MULTIPLY',g.m_('MULTIPLY',gum,keep),.55*stain),col,(.035,.032,.03))
    r=g.m_('SUBTRACT',g.ramp(mid,.3,.75,rough-.05,rough+.08),g.m_('MULTIPLY',g.ramp(big,.5,.8),.10+wet))
    return g.done(g.pbr(col,r,g.bump(h,bump,1.),spec=.42))
def glass(name,tint=(.86,.92,.90),wave=.0035,dirt=.05,boost=0.,pane=1.25,gain=1.75):
    g=G(name);o=g.xyz();cell=g.n('ShaderNodeTexWhiteNoise',{0:g.n('ShaderNodeCombineXYZ',{0:g.m_('FLOOR',g.m_('DIVIDE',o[0],pane)),1:g.m_('FLOOR',g.m_('DIVIDE',o[1],pane)),2:0.}).outputs[0]},noise_dimensions='3D').outputs[1]
    tilt=g.n('ShaderNodeVectorMath',{0:g.n('ShaderNodeVectorMath',{0:cell,1:(.5,.5,.5)},operation='SUBTRACT').outputs[0],3:.006},operation='SCALE').outputs[0]
    nn=g.n('ShaderNodeVectorMath',{0:g.n('ShaderNodeVectorMath',{0:g.bump(g.noise(.9,1,.4),wave,1.),1:tilt},operation='ADD').outputs[0]},operation='NORMALIZE').outputs[0]
    fr=g.m_('ADD',g.n('ShaderNodeFresnel',{'IOR':1.5,'Normal':nn}).outputs[0],boost,clamp=True);fr=g.m_('MULTIPLY',fr,gain,clamp=True)
    sh=g.n('ShaderNodeMixShader',{0:fr,1:g.n('ShaderNodeBsdfTransparent',{0:tint}).outputs[0],2:g.n('ShaderNodeBsdfGlossy',{'Color':(.95,.97,.98,1),'Roughness':.004,'Normal':nn}).outputs[0]})
    d=g.m_('MULTIPLY',g.ramp(g.noise(2.6,7,.75),.45,.85),dirt);sh=g.n('ShaderNodeMixShader',{0:d,1:sh.outputs[0],2:g.n('ShaderNodeBsdfDiffuse',{0:(.55,.53,.48,1)}).outputs[0]})
    return g.done(sh.outputs[0])
def facade(name,base='#24333f',boost=.16,cellw=1.6,cellh=2.9,arc=None,lit=.5):
    """Mirror-like upper glazing: sky reflections over dim rooms, some with blinds or lights on."""
    g=G(name);o=g.xyz();u=g.m_('MULTIPLY',g.m_('ARCTAN2',o[1],o[0]),arc) if arc else g.m_('ADD',o[0],o[1])
    fu=g.m_('DIVIDE',u,cellw);cu=g.m_('FLOOR',fu);cz=g.m_('FLOOR',g.m_('DIVIDE',o[2],cellh))
    w=g.n('ShaderNodeTexWhiteNoise',{0:g.n('ShaderNodeCombineXYZ',{0:cu,1:cz,2:3.}).outputs[0]},noise_dimensions='3D');r=g.n('ShaderNodeSeparateColor',{0:w.outputs[1]}).outputs
    col=g.mix(g.ramp(r[0],.0,1.),lin(base),lin('#3c4d57'));hz=g.m_('FRACT',g.m_('DIVIDE',o[2],cellh));blind=g.m_('MULTIPLY',g.m_('GREATER_THAN',r[1],.70),g.m_('GREATER_THAN',hz,g.m_('MULTIPLY',r[2],.75)))
    col=g.mix(blind,col,(.52,.50,.45));col=g.tone(col,g.ramp(g.noise(1.3,4,.6),.2,.8,.7,1.25))
    tilt=g.n('ShaderNodeVectorMath',{0:g.n('ShaderNodeVectorMath',{0:w.outputs[1],1:(.5,.5,.5)},operation='SUBTRACT').outputs[0],3:.012},operation='SCALE').outputs[0]
    nn=g.n('ShaderNodeVectorMath',{0:g.n('ShaderNodeVectorMath',{0:g.bump(g.noise(.7,1,.4),.012,1.),1:tilt},operation='ADD').outputs[0]},operation='NORMALIZE').outputs[0]
    fr=g.m_('ADD',g.m_('MULTIPLY',g.n('ShaderNodeFresnel',{'IOR':1.5,'Normal':nn}).outputs[0],1.5),boost,clamp=True)
    lamp=g.n('ShaderNodeEmission',{0:(1.,.86,.62,1),1:g.m_('MULTIPLY',g.m_('MULTIPLY',g.m_('GREATER_THAN',r[2],.72),g.ramp(hz,.55,1.)),lit)})
    body=g.n('ShaderNodeAddShader');g.put(body.inputs[0],g.n('ShaderNodeBsdfDiffuse',{0:col}).outputs[0]);g.put(body.inputs[1],lamp.outputs[0])
    return g.done(g.n('ShaderNodeMixShader',{0:fr,1:body.outputs[0],2:g.n('ShaderNodeBsdfGlossy',{'Color':(.86,.93,.97,1),'Roughness':.01,'Normal':nn}).outputs[0]}).outputs[0])
def leafmat(name,dark,mid,light,trans=.42,rough=.42):
    g=G(name);t=g.n('ShaderNodeAttribute',attribute_name='tint').outputs['Fac'];r=g.n('ShaderNodeObjectInfo').outputs['Random']
    t=g.m_('ADD',t,g.m_('MULTIPLY',g.m_('SUBTRACT',r,.5),.22),clamp=True)
    c=g.mix(g.ramp(t,.0,.5),lin(dark),lin(mid));c=g.mix(g.ramp(t,.5,1.),c,lin(light))
    tr=g.mix(1.,g.tone(c,1.75),(1.,1.02,.42),'MULTIPLY')
    s=g.n('ShaderNodeMixShader',{0:trans,1:g.pbr(c,rough,None,spec=.45),2:g.n('ShaderNodeBsdfTranslucent',{0:tr}).outputs[0]});return g.done(s.outputs[0])
def bark(name):
    g=G(name);v=g.n('ShaderNodeTexCoord').outputs['Object'];sv=g.scale(v,(1,1,.55))
    a=g.noise(7,5,.6,sv,.6);b=g.noise(11,4,.6,g.scale(v,(1,1,.5),(5,3,1)),.4);c=g.mix(g.ramp(a,.42,.52),lin('#8b8166'),lin('#b9ad8e'));c=g.mix(g.ramp(b,.55,.62),c,lin('#6d6a52'))
    return g.done(g.pbr(g.tone(c,g.ramp(g.noise(60,3,.6,v),.2,.8,.85,1.1)),.85,g.bump(g.m_('ADD',g.ramp(a,.42,.52),g.ramp(b,.55,.62)),.006,.8),spec=.25))
def emit(name,col,s):
    g=G(name);return g.done(g.n('ShaderNodeEmission',{0:tuple(col)+(1,),1:s}).outputs[0])
def cloth(name,hexcol,tr=.35):
    g=G(name);c=lin(hexcol);n=g.noise(1.4,5,.6);col=g.tone(c,g.ramp(n,.25,.75,.9,1.03));nn=g.bump(g.m_('ADD',g.noise(420,1,.5),g.m_('MULTIPLY',g.noise(2.2,3,.5),14.)),.0016,1.)
    return g.done(g.n('ShaderNodeMixShader',{0:tr,1:g.pbr(col,.8,nn,spec=.3),2:g.n('ShaderNodeBsdfTranslucent',{0:col}).outputs[0]}).outputs[0])
def printed(name,file,rough=.32,glow=0.):
    g=G(name);c=g.image(file,uv=True,ext='EXTEND');d=g.ramp(g.noise(2.2,6,.7),.3,.8,1.02,.90);return g.done(g.pbr(g.tone(c,d),rough,None,spec=.5,Emission_Color=c,Emission_Strength=glow))
def water(name):
    g=G(name);a=g.noise(2.2,4,.55,None,.8);b=g.noise(9,3,.55,None,.6);h=g.m_('ADD',g.m_('MULTIPLY',a,1.),g.m_('MULTIPLY',b,.35))
    return g.done(g.pbr((.006,.012,.013),.035,g.bump(h,.055,1.),spec=.5,IOR=1.33))
def asphalt(name):
    g=G(name);v=g.n('ShaderNodeTexVoronoi',{'Vector':g.pos,'Scale':110.});agg=g.n('ShaderNodeSeparateColor',{0:v.outputs['Color']}).outputs[0];big=g.noise(.4,6,.6)
    c=g.tone((.105,.105,.108),g.m_('MULTIPLY',g.ramp(agg,0,1,.72,1.35),g.ramp(big,.25,.75,.82,1.12)));return g.done(g.pbr(c,.86,g.bump(v.outputs['Distance'],.006,.9),spec=.35))
def turf(name):
    g=G(name);n=g.noise(.5,5,.6);return g.done(g.pbr(g.mix(g.ramp(n,.3,.7),lin('#86a34e'),lin('#a3bb69')),.9,g.bump(g.noise(240,2,.6),.012,1.),spec=.15))
def blade(name):
    g=G(name);t=g.n('ShaderNodeAttribute',attribute_name='tint').outputs['Fac'];n=g.noise(.5,5,.6);c=g.mix(t,lin('#86a750'),lin('#d3e3a0'));c=g.tone(c,g.ramp(n,.3,.7,.86,1.1))
    return g.done(g.n('ShaderNodeMixShader',{0:.45,1:g.pbr(c,.55,None,spec=.3),2:g.n('ShaderNodeBsdfTranslucent',{0:g.tone(c,1.3)}).outputs[0]}).outputs[0])
def bronze(name):
    g=G(name);a=g.noise(3.2,7,.68);b=g.noise(12,6,.7);k=g.m_('MULTIPLY',g.ramp(a,.56,.82),.55);c=g.mix(k,lin('#43311f'),lin('#61786a'));c=g.mix(g.m_('MULTIPLY',g.ramp(b,.5,.8),.6),c,lin('#1c1611'))
    return g.done(g.pbr(c,g.ramp(k,0,1,.34,.72),g.bump(g.m_('ADD',b,a),.006,.8,g.bevel(.012)),g.ramp(k,0,1,.92,.25)))
def wood(name,hexa,hexb,plank=.14,axis=0,rough=.5):
    g=G(name);o=g.xyz();p=g.m_('DIVIDE',o[axis],plank);r=g.n('ShaderNodeTexWhiteNoise',{1:g.m_('FLOOR',p)},noise_dimensions='1D').outputs[0]
    sc=[1.2]*3;sc[axis]=26;gr=g.noise(1.,5,.6,g.scale(g.pos,tuple(sc)),1.2);c=g.mix(g.ramp(gr,.3,.7),lin(hexa),lin(hexb));c=g.tone(c,g.ramp(r,0,1,.72,1.16))
    f=g.m_('ABSOLUTE',g.m_('SUBTRACT',g.m_('FRACT',p),.5));gap=g.ramp(f,.47,.495,1.,0.);return g.done(g.pbr(g.tone(c,g.ramp(gap,0,1,.25,1.)),rough,g.bump(gap,.004),spec=.4))

def gloss(name,hexcol,rough=.24):
    """Gloss paint over blockwork, with its level joints showing, as in the stairwell."""
    g=G(name);n=g.noise(1.1,4,.6);z=g.xyz()[2];j=g.m_('ABSOLUTE',g.m_('SUBTRACT',g.m_('FRACT',g.m_('DIVIDE',g.m_('ADD',z,g.m_('MULTIPLY',g.noise(3.,2,.5),.006)),.30)),.5));line=g.ramp(j,.484,.499,0.,1.)
    c=g.tone(lin(hexcol),g.ramp(n,.25,.75,.95,1.03));c=g.mix(g.m_('MULTIPLY',line,.30),c,(.30,.29,.28,1));h=g.m_('SUBTRACT',g.m_('MULTIPLY',g.noise(26,2,.5),.05),g.m_('MULTIPLY',line,1.))
    return g.done(g.pbr(c,g.ramp(g.noise(5,4,.6),.3,.7,rough+.06,rough+.16),g.bump(h,.004,1.),spec=.5))
def alpha_print(name,file,rough=.5):
    """White reads as clear, ink reads as solid: for logos on glass or film."""
    g=G(name);c=g.image(file,uv=True,ext='EXTEND');return g.done(g.pbr(c,rough,None,spec=.4))
def film(name,file=None,clear=.45):
    """Frosted film on glass: softly lit from both sides, and partly see-through."""
    g=G(name);c=g.image(file,uv=True,ext='EXTEND') if file else (.93,.95,.94,1);body=g.n('ShaderNodeMixShader',{0:.5,1:g.pbr(c,.45,None,spec=.4),2:g.n('ShaderNodeBsdfTranslucent',{0:c}).outputs[0]}).outputs[0]
    return g.done(g.n('ShaderNodeMixShader',{0:clear,1:body,2:g.n('ShaderNodeBsdfTransparent',{0:c}).outputs[0]}).outputs[0])
def carpaint(name,hexcol,kind,L,Wd,flake=.0):
    """Paint, glass, trim and lamps chosen from maps drawn for each side of the car (object space, front at x=0)."""
    g=G(name);tc=g.n('ShaderNodeTexCoord').outputs['Object'];o=g.n('ShaderNodeSeparateXYZ',{0:tc}).outputs;nw=g.n('ShaderNodeVectorTransform',{0:g.n('ShaderNodeNewGeometry').outputs['True Normal']},vector_type='NORMAL',convert_from='WORLD',convert_to='OBJECT').outputs[0];nn=g.n('ShaderNodeSeparateXYZ',{0:nw}).outputs
    ns=g.n('ShaderNodeSeparateXYZ',{0:g.n('ShaderNodeVectorTransform',{0:g.n('ShaderNodeNewGeometry').outputs['Normal']},vector_type='NORMAL',convert_from='WORLD',convert_to='OBJECT').outputs[0]}).outputs
    def tex(n,u,w):
        im=bpy.data.images.load(D+f'tex/car_{kind}_{n}.png',check_existing=True);im.colorspace_settings.name='Non-Color';uv=g.n('ShaderNodeCombineXYZ',{0:g.m_('DIVIDE',u,w),1:g.m_('DIVIDE',o[2],2.2)}).outputs[0]
        x=g.n('ShaderNodeTexImage',image=im,extension='EXTEND');g.put(x.inputs[0],uv);return x.outputs[0]
    yy=g.m_('ADD',o[1],Wd/2+.05);side=g.m_('GREATER_THAN',g.m_('ABSOLUTE',ns[1]),.62);fr=g.m_('LESS_THAN',ns[0],-.22);re=g.m_('GREATER_THAN',ns[0],.22)
    def pick(s): 
        b=g.mix(fr,(0,0,0,1) if not s else (1,1,1,1),tex('front'+s,yy,Wd+.1));b=g.mix(re,b,tex('rear'+s,yy,Wd+.1));return g.mix(side,b,tex('side'+s,o[0],L))
    q=g.n('ShaderNodeSeparateColor',{0:pick('')}).outputs;gap=g.n('ShaderNodeSeparateColor',{0:pick('gap')}).outputs[0]
    up=g.m_('MULTIPLY',g.m_('LESS_THAN',nn[2],-.6),g.m_('LESS_THAN',o[2],.55));base=g.mix(g.m_('MULTIPLY',g.m_('SUBTRACT',1.,gap),.92),lin(hexcol),(.01,.01,.01));dirt=g.m_('MULTIPLY',g.ramp(o[2],.25,.75,.35,0.),g.ramp(g.noise(4,5,.7),.35,.7));base=g.mix(dirt,base,(.16,.13,.10))
    paint=g.pbr(base,g.m_('ADD',.34,g.m_('MULTIPLY',dirt,.4)),None,flake,Coat_Weight=1.,Coat_Roughness=.035)
    gls=g.pbr((.012,.016,.018),.02,None,0.,.75);trim=g.pbr((.018,.018,.019),.55,None,0.,.4);front=g.m_('LESS_THAN',o[0],L*.5)
    lit=g.ramp(q[2],.74,.96);lamp=g.pbr(g.mix(front,(.34,.012,.010),g.mix(lit,(.022,.024,.027),(.80,.82,.85))),.10,g.bump(g.m_('MULTIPLY',g.m_('SUBTRACT',1.,front),g.m_('SINE',g.m_('MULTIPLY',o[2],420.))),.0012,.5),g.m_('MULTIPLY',g.m_('MULTIPLY',lit,front),.85),.7,Coat_Weight=1.,Coat_Roughness=.02)
    s=g.n('ShaderNodeMixShader',{0:g.ramp(q[1],.35,.65),1:paint,2:trim}).outputs[0];s=g.n('ShaderNodeMixShader',{0:g.ramp(q[0],.35,.65),1:s,2:gls}).outputs[0];s=g.n('ShaderNodeMixShader',{0:g.ramp(q[2],.35,.65),1:s,2:lamp}).outputs[0];s=g.n('ShaderNodeMixShader',{0:up,1:s,2:trim}).outputs[0];return g.done(s)
def goods(name):
    g=G(name);c=g.n('ShaderNodeAttribute',attribute_name='col').outputs['Color'];w=g.n('ShaderNodeTexVoronoi',{'Vector':g.pos,'Scale':34.,'Randomness':.9});return g.done(g.pbr(g.mix(g.ramp(w.outputs['Distance'],.30,.36),(.85,.83,.78,1),c),.42,None,spec=.45))
