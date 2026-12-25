"""Render the imagined places for the film shots with Blender (pip install bpy, plus opencv-python).

  python3 tools/stories/render_scenes.py lab|prints|camp|gold|clay|grain WIDTH HEIGHT SAMPLES OUT.png [THREADS]

lab: Patterson's bench. prints: a trail like the one at Laetoli. camp: Hadar at night. gold: the foundation
tablets of Darius, after the finds in the Apadana (needs old-persian.ttf from tools/places/persepolis, set FONT). clay: tablets
as they lay in the ground, grain: one of them close by. The wedges on the clay only look like Elamite. All are imagined.
"""
import bpy,cv2,numpy as np,math,sys
from mathutils import Vector,noise
which,W,H,samples,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
TH=int(sys.argv[6]) if len(sys.argv)>6 else 2
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=samples;S.cycles.use_denoising=True;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.03
S.render.resolution_x,S.render.resolution_y=W,H;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.threads_mode='FIXED';S.render.threads=TH;S.cycles.caustics_refractive=False;S.cycles.caustics_reflective=False
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;BG=wd.node_tree.nodes['Background']
def N(m,t,**k):
    n=m.node_tree.nodes.new(t)
    for a,b in k.items():
        if a in n.inputs:n.inputs[a].default_value=b
        else:setattr(n,a,b)
    return n
def pr(name,col,rough=.5,metal=0,**k):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    for a,v in k.items():b.inputs[a.replace('_',' ')].default_value=v
    return m
def B(m):return [n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
def noisy(m,c1,c2,scale,bump=0,dist=.002,detail=10,coord='Object',rough=.6):
    L=m.node_tree.links;tc=N(m,'ShaderNodeTexCoord');a=N(m,'ShaderNodeTexNoise',Scale=scale,Detail=detail,Roughness=rough);L.new(tc.outputs[coord],a.inputs['Vector']);r=N(m,'ShaderNodeValToRGB');r.color_ramp.elements[0].position=.32;r.color_ramp.elements[1].position=.70;r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].color=(*c2,1);L.new(a.outputs[0],r.inputs[0]);L.new(r.outputs[0],B(m).inputs['Base Color'])
    if bump:
        f=N(m,'ShaderNodeTexNoise',Scale=scale*6,Detail=8.,Roughness=.7);L.new(tc.outputs[coord],f.inputs['Vector']);b=N(m,'ShaderNodeBump',Strength=bump,Distance=dist);L.new(f.outputs[0],b.inputs['Height']);L.new(b.outputs[0],B(m).inputs['Normal'])
    return m
def ob(name,v,f,m,smooth=True,at=(0,0,0)):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,q)) for q in v],[],[tuple(int(i) for i in q) for q in f]);me.update();o=bpy.data.objects.new(name,me);S.collection.objects.link(o);o.location=at;me.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def grid(name,X,Y,Z,m):
    h,w=X.shape;me=bpy.data.meshes.new(name);co=np.stack([X,Y,Z],-1).reshape(-1,3).astype(np.float32);i=np.arange(h*w).reshape(h,w);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    me.vertices.add(len(co));me.vertices.foreach_set('co',co.ravel());me.loops.add(q.size);me.loops.foreach_set('vertex_index',q.ravel());me.polygons.add(len(q));me.polygons.foreach_set('loop_start',np.arange(0,q.size,4));me.polygons.foreach_set('use_smooth',np.ones(len(q),bool));me.update(calc_edges=True);me.materials.append(m);o=bpy.data.objects.new(name,me);S.collection.objects.link(o);return o
def lathe(name,prof,m,at,n=96):
    v=[];f=[];k=len(prof)
    for i in range(n):
        a=i/n*2*math.pi
        for r,z in prof:v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(n):
        for j in range(k-1):f.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1))
    return ob(name,v,f,m,True,at)
def light(t,at,to,power,col,size=.5,**k):
    d=bpy.data.lights.new('l',t);d.energy=power;d.color=col
    if t=='AREA':d.size=size
    elif t=='SUN':d.angle=size
    else:d.shadow_soft_size=size
    for a,b in k.items():setattr(d,a,b)
    o=bpy.data.objects.new('l',d);S.collection.objects.link(o);o.location=at;o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler();return o
def camera(at,to,lens,focus=None,fstop=2.8):
    c=bpy.data.cameras.new('c');c.lens=lens;c.clip_end=5000;c.clip_start=.005;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);o.location=at;o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler();S.camera=o
    if focus:c.dof.use_dof=True;c.dof.focus_distance=focus;c.dof.aperture_fstop=fstop
rng=np.random.default_rng(4)
def fb(h,w,scales,seed=1):
    r=np.random.default_rng(seed);o=np.zeros((h,w),np.float32)
    for s,a in scales:o+=a*cv2.resize(r.normal(size=(max(2,int(h/s)+2),max(2,int(w/s)+2))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    return o
if which=='lab':
    BG.inputs[0].default_value=(.012,.016,.022,1);BG.inputs[1].default_value=1
    top=noisy(pr('top',(.02,.02,.02),.22),(.012,.012,.013),(.03,.028,.026),9,.05,.0004);ob('t',[(-3,-1.2,0),(3,-1.2,0),(3,1.0,0),(-3,1.0,0)],[(0,1,2,3)],top,False)
    wall=noisy(pr('wall',(.10,.10,.09),.9),(.045,.05,.05),(.075,.08,.075),2.5);ob('w',[(-6,2.6,-1),(6,2.6,-1),(6,2.6,4),(-6,2.6,4)],[(0,1,2,3)],wall,False)
    glass=pr('glass',(1,1,1),.0,0,Transmission_Weight=1.,IOR=1.47);por=pr('por',(.82,.80,.76),.18,0,Coat_Weight=.6);clear=pr('water',(.93,.97,1.),0,0,Transmission_Weight=1.,IOR=1.33);amber=pr('acid',(1.,.72,.28),0,0,Transmission_Weight=1.,IOR=1.34)
    def beaker(at,r,h,fill=.5,mt=clear):
        t=.0016;p=[(0,0),(r-.004,0),(r,.004),(r,h-.004),(r+.003,h),(r+.0015,h+.001),(r-t,h-.005),(r-t,.006),(r-t-.004,.0025),(0,.0025)];lathe('b',p,glass,at)
        if fill:lathe('f',[(0,.0027),(r-t-.0045,.0027),(r-t-.0004,.0065),(r-t-.0004,h*fill),(r-t-.0015,h*fill-.0008),(0,h*fill-.0012)],mt,at)
    def flask(at,s,fill=.35,mt=clear):
        P=[(0,0),(.9,0),(1.,.06),(.98,.16),(.36,1.15),(.30,1.3),(.30,1.62),(.36,1.66)];p=[(a*s,b*s) for a,b in P];t=.0016;q=p+[(a-t if a else 0,b if i==7 else b+t*.6) for i,(a,b) in list(enumerate(p))[::-1]];lathe('fl',q,glass,at)
        z=fill*1.0;lathe('ff',[(0,t*1.2),(.9*s-t,t*1.2),(.985*s-t*1.2,.07*s),(.96*s-t*1.2,.17*s),((.98-(z-.16)*.626)*s-t*1.3,z*s),(0,z*s-.0006)],mt,at)
    beaker((-.155,.10,0),.038,.105,.42);beaker((.18,.20,0),.05,.14,.55);flask((-.29,.27,0),.062,.4,amber);flask((.33,.10,0),.05,.3);flask((.06,.42,0),.06,.4);beaker((-.45,.5,0),.05,.15,.3);flask((.5,.55,0),.07,.35,amber);beaker((-.02,.62,0),.045,.12,.6)
    # crucible with the sample
    lathe('cr',[(0,.0),(.014,0),(.016,.002),(.027,.030),(.0285,.034),(.027,.0345),(.0255,.032),(.0145,.006),(0,.004)],por,(0,0,0));lathe('dish',[(0,0),(.034,0),(.052,.010),(.054,.011),(.053,.0125),(.034,.003),(0,.003)],por,(.105,-.035,0))
    iron=noisy(pr('iron',(.3,.28,.26),.32,1.),(.16,.13,.11),(.55,.52,.48),60,.5,.0006)
    def lump(at,s,seed):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1,location=at);o=bpy.context.object
        for v in o.data.vertices:
            c=v.co*1.;d=1+.30*noise.noise(c*1.3+Vector((seed,0,0)))+.12*noise.noise(c*3.1+Vector((seed,3,0)))+.03*noise.noise(c*9);v.co=Vector((c.x*d*s*1.25,c.y*d*s,c.z*d*s*.75))
        for p in o.data.polygons:p.use_smooth=True
        o.data.materials.append(iron)
    lump((.105,-.035,.012),.0125,2);lump((.120,-.052,.007),.0045,7);lump((.088,-.048,.006),.0035,9);lump((0,0,.018),.011,5)
    # tweezers
    steel=pr('st',(.7,.7,.7),.22,1.)
    for s in(-1,1):
        pts=[(-.06+s*.0008,-.085,.004),(-.105+s*.004,-.045,.004),(-.17+s*.001,.0,.004)];v=[];f=[]
        for i in range(13):
            u=i/12;a=(1-u)**2*np.array(pts[0])+2*u*(1-u)*np.array(pts[1])+u*u*np.array(pts[2]);wz=.0012+.003*u
            v+=[(a[0]-.0005,a[1],a[2]-wz),(a[0]+.0005,a[1]+.0006,a[2]-wz),(a[0]+.0005,a[1]+.0006,a[2]+wz),(a[0]-.0005,a[1],a[2]+wz)]
        for i in range(12):
            for j in range(4):f.append((i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j))
        ob('tw',v,f,steel)
    win=bpy.data.materials.new('win');win.use_nodes=True;win.node_tree.nodes.clear();e=N(win,'ShaderNodeEmission',Color=(.75,.87,1.,1),Strength=1.5);o=N(win,'ShaderNodeOutputMaterial');win.node_tree.links.new(e.outputs[0],o.inputs[0])
    for i in range(5):
        for j in range(3):x=-1.35+i*.42;z=-.05+j*.42;ob('wn',[(x,2.5,z),(x+.37,2.5,z),(x+.37,2.5,z+.37),(x,2.5,z+.37)],[(0,1,2,3)],win,False)
    light('AREA',(-1.1,.75,1.0),(0,0,.0),44,(1.,.84,.62),.16);light('AREA',(.9,1.3,.7),(.05,.05,.05),5,(.55,.75,1.),.6);light('AREA',(.2,-1.2,.9),(0,0,0),1.2,(.8,.9,1.),1.)
    camera((.10,-.60,.185),(.04,.03,.052),46,.63,4.5);S.view_settings.exposure=.3
if which=='prints':
    BG.inputs[0].default_value=(.30,.42,.62,1);BG.inputs[1].default_value=.5
    n=2000;x=np.linspace(-2.6,2.6,n);y=np.linspace(-1.2,6.2,int(n*7.4/5.2));X,Y=np.meshgrid(x,y);h,w=X.shape;pp=n/5.2
    Z=fb(h,w,[(500,.010),(170,.005),(60,.0018),(18,.0007),(6,.0004),(2.2,.00022)],3)
    def print_(cx,cy,ang,L,side,deep):
        global Z
        R=.75*L;i0,i1=np.searchsorted(y,[cy-R,cy+R]);j0,j1=np.searchsorted(x,[cx-R,cx+R])
        xx,yy=X[i0:i1,j0:j1]-cx,Y[i0:i1,j0:j1]-cy;c,s=math.cos(ang),math.sin(ang);u=(xx*c+yy*s)/L*side;v=(-xx*s+yy*c)/L # v along the foot, u to the outside
        jx=fb(*u.shape,[(26,.006),(9,.003)],int(cx*997+cy*131)%9999);u=u+jx;v=v+jx[::-1]
        def el(a,b,ra,rb,rot=0):
            cc,ss=math.cos(rot),math.sin(rot);p,q=u-a,v-b;return np.sqrt(((p*cc+q*ss)/ra)**2+((-p*ss+q*cc)/rb)**2)
        soft=lambda d,k:1/(1+np.exp((d-1)*k))
        heel=soft(el(.0,-.33,.135,.165),11);ball=soft(el(.02,.17,.205,.135,-.15),10);mid=soft(el(.06,-.08,.105,.26,.03),8)*.62;big=soft(el(-.115,.375,.078,.105),8)*.95
        toes=np.max([soft(el(a,b,.046,.062),5)*d for a,b,d in[(-.010,.352,.74),(.058,.332,.68),(.118,.300,.62),(.168,.258,.55)]],0)
        dep=np.max([heel,ball*.86,mid,big,toes],0);dep=cv2.GaussianBlur(dep,(0,0),max(.6,L*pp*.010));edge=cv2.GaussianBlur((dep>.32).astype(np.float32),(0,0),L*pp*.05)-cv2.GaussianBlur((dep>.32).astype(np.float32),(0,0),L*pp*.012)
        Z[i0:i1,j0:j1]=Z[i0:i1,j0:j1]*(1-.6*dep)-dep*deep+np.clip(edge,0,1)*deep*.55
    def trail(x0,y0,step,wid,L,deep,k):
        for i in range(k):
            s=1 if i%2 else -1;yy=y0+i*step;print_(x0+s*wid+.05*math.sin(yy*1.1)+rng.normal()*.006,yy+rng.normal()*.01,rng.normal()*.03-s*.07,L*(1+rng.normal()*.015),s,deep*(1+rng.normal()*.08))
    trail(-.18,-.78,.435,.055,.262,.030,16);trail(.24,-.60,.40,.05,.20,.022,17)
    # rain pits and small animal tracks
    for _ in range(5200):
        cx,cy=rng.uniform(-2.5,2.5),rng.uniform(-1.1,6);r=rng.uniform(.003,.0075);i,j=int((cy+1.2)*pp),int((cx+2.6)*pp);k=int(r*pp*2)+2
        if i-k<0 or j-k<0 or i+k>=h or j+k>=w:continue
        g=np.hypot(*np.mgrid[-k:k+1,-k:k+1])/(r*pp);Z[i-k:i+k+1,j-k:j+k+1]+=-.0016*np.exp(-g**2*1.3)+.0009*np.exp(-((g-1.35)*2.6)**2)
    ash=noisy(pr('ash',(.3,.28,.25),.92),(.20,.175,.15),(.36,.325,.285),3.2,.35,.0016);grid('g',X,Y,Z,ash)
    F=noisy(pr('far',(.3,.28,.25),.95),(.17,.15,.125),(.33,.30,.26),.6,.3,.02);xx,yy=np.meshgrid(np.linspace(-60,60,500),np.linspace(6.15,130,500));zz=fb(500,500,[(80,.25),(25,.10),(8,.03)],8)*np.clip((yy-6.15)/14,0,1);grid('f',xx,yy,zz-.004,F)
    for s in(-1,1):
        a,b=np.meshgrid(np.linspace(2.59,40,300) if s>0 else np.linspace(-40,-2.59,300),np.linspace(-4,6.2,120));grid('s',a,b,fb(120,300,[(20,.012),(6,.004)],9+s)-.004,F)
    peb=noisy(pr('pb',(.2,.18,.16),.9),(.07,.06,.055),(.22,.19,.17),20,.4,.002)
    for _ in range(700):
        cx,cy=rng.uniform(-2.4,2.4),rng.uniform(-1,6);r=.003+.012*rng.random()**4;i,j=int((cy+1.2)*pp),int((cx+2.6)*pp)
        if min(abs(cx+.18),abs(cx-.24))<.13 and r>.004:continue
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r,location=(cx,cy,Z[min(i,h-1),min(j,w-1)]+r*.2));o=bpy.context.object;o.scale=(1,rng.uniform(.6,1),rng.uniform(.5,.8));o.rotation_euler=(0,0,rng.random()*6);o.data.materials.append(peb)
        for v in o.data.vertices:v.co*=1+.25*noise.noise(v.co*180+Vector((cx*50,0,0)))
    light('SUN',(-6,3.4,2.0),(0,0,0),6.0,(1.,.70,.42),.012)
    camera((.03,-1.08,.74),(.03,.27,-.02),30,1.30,7.)
if which=='camp':
    L=wd.node_tree.links;nd=wd.node_tree.nodes;tc=nd.new('ShaderNodeTexCoord');BG.inputs[1].default_value=1.
    class M:node_tree=wd.node_tree
    vo=N(M,'ShaderNodeTexVoronoi',Scale=170.);L.new(tc.outputs['Generated'],vo.inputs['Vector']);st=N(M,'ShaderNodeMath',operation='LESS_THAN');st.inputs[1].default_value=.085;L.new(vo.outputs['Distance'],st.inputs[0]);cr=N(M,'ShaderNodeSeparateColor');L.new(vo.outputs['Color'],cr.inputs[0]);pw=N(M,'ShaderNodeMath',operation='POWER');pw.inputs[1].default_value=9.;L.new(cr.outputs[0],pw.inputs[0]);mu=N(M,'ShaderNodeMath',operation='MULTIPLY');L.new(st.outputs[0],mu.inputs[0]);L.new(pw.outputs[0],mu.inputs[1])
    sep=N(M,'ShaderNodeSeparateXYZ');L.new(tc.outputs['Generated'],sep.inputs[0]);mr=N(M,'ShaderNodeValToRGB');e=mr.color_ramp.elements;e[0].position=0.;e[0].color=(.030,.026,.040,1);e[1].position=.55;e[1].color=(.003,.005,.014,1);L.new(sep.outputs[2],mr.inputs[0])
    # milky way: a tilted band broken up by noise
    dt=N(M,'ShaderNodeVectorMath',operation='DOT_PRODUCT');dt.inputs[1].default_value=(.80,-.14,-.60);L.new(tc.outputs['Generated'],dt.inputs[0]);nz=N(M,'ShaderNodeTexNoise',Scale=7.,Detail=12.,Roughness=.72);L.new(tc.outputs['Generated'],nz.inputs['Vector'])
    ab=N(M,'ShaderNodeMath',operation='ABSOLUTE');ad=N(M,'ShaderNodeMath',operation='ADD');n2=N(M,'ShaderNodeMath',operation='MULTIPLY_ADD');n2.inputs[1].default_value=.35;n2.inputs[2].default_value=-.175;L.new(nz.outputs[0],n2.inputs[0]);L.new(dt.outputs['Value'],ad.inputs[0]);L.new(n2.outputs[0],ad.inputs[1]);L.new(ad.outputs[0],ab.inputs[0]);bd=N(M,'ShaderNodeValToRGB');e=bd.color_ramp.elements;e[0].position=0;e[0].color=(.060,.052,.062,1);e[1].position=.17;e[1].color=(0,0,0,1);L.new(ab.outputs[0],bd.inputs[0]);k=N(M,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');k.inputs[0].default_value=1.;L.new(bd.outputs[0],k.inputs[6]);cn=N(M,'ShaderNodeValToRGB');e=cn.color_ramp.elements;e[0].position=.44;e[0].color=(.04,.04,.05,1);e[1].position=.60;e[1].color=(1.5,1.4,1.3,1);L.new(nz.outputs[0],cn.inputs[0]);L.new(cn.outputs[0],k.inputs[7])
    a1=N(M,'ShaderNodeMix',data_type='RGBA',blend_type='ADD');a1.inputs[0].default_value=1.;L.new(mr.outputs[0],a1.inputs[6]);L.new(k.outputs[2],a1.inputs[7]);a2=N(M,'ShaderNodeMix',data_type='RGBA',blend_type='ADD');a2.inputs[0].default_value=1.;L.new(a1.outputs[2],a2.inputs[6]);sc=N(M,'ShaderNodeCombineColor');s3=N(M,'ShaderNodeMath',operation='MULTIPLY');s3.inputs[1].default_value=4.;L.new(mu.outputs[0],s3.inputs[0])
    for i in range(3):L.new(s3.outputs[0],sc.inputs[i])
    L.new(sc.outputs[0],a2.inputs[7]);L.new(a2.outputs[2],BG.inputs[0])
    dirt=noisy(pr('dirt',(.2,.15,.1),.95),(.12,.085,.06),(.27,.20,.14),1.6,.5,.02);xx,yy=np.meshgrid(np.linspace(-45,45,900),np.linspace(-12,60,720));gz=fb(720,900,[(200,.15),(60,.06),(15,.02),(4,.008)],5);grid('d',xx,yy,gz*np.clip(np.hypot(xx,yy-4)/12,.25,1),dirt)
    hill=pr('hill',(.035,.028,.025),1.);t=np.linspace(-1,1,500);ridge=lambda s,hh:hh*(.55+.45*np.array([noise.fractal(Vector((q*5+s,s,0)),.8,2.,6) for q in t]))
    for d,hh,s in[(300,26,3),(190,13,8)]:
        r=np.clip(ridge(s,hh),.5,None);XX=np.stack([t*d*1.3]*2);YY=np.full_like(XX,d);ZZ=np.stack([np.full(500,-5.),r]);grid('h',XX,YY,ZZ,hill)
    def canvas(col):
        m=bpy.data.materials.new('cv');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=N(m,'ShaderNodeOutputMaterial');mx=N(m,'ShaderNodeMixShader');mx.inputs[0].default_value=.55;d=N(m,'ShaderNodeBsdfDiffuse',Color=(*col,1));tr=N(m,'ShaderNodeBsdfTranslucent',Color=(*col,1));w=N(m,'ShaderNodeTexNoise',Scale=2.,Detail=8.);tc=N(m,'ShaderNodeTexCoord');nt.links.new(tc.outputs['Object'],w.inputs['Vector']);b=N(m,'ShaderNodeBump',Strength=.35,Distance=.05);nt.links.new(w.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],d.inputs['Normal']);nt.links.new(b.outputs[0],tr.inputs['Normal']);nt.links.new(d.outputs[0],mx.inputs[1]);nt.links.new(tr.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs[0]);return m
    cv=canvas((.62,.50,.33));pole=pr('pole',(.12,.08,.05),.8)
    def rod(a,b,r=.02,m=pole):
        a,b=Vector(a),Vector(b);bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=(b-a).length,location=(a+b)/2);o=bpy.context.object;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
    def tent(cx,cy,rot,Lx=3.6,wd_=1.55,wall=.75,top=2.15,lamp=60,open_=.55,seed=1):
        c,s=math.cos(rot),math.sin(rot);T=lambda p:(cx+p[0]*c-p[1]*s,cy+p[0]*s+p[1]*c,p[2])
        n1,n2=70,60;u=np.linspace(-1,1,n1);v=np.linspace(0,1,n2);U,V=np.meshgrid(u,v);a=np.abs(U)
        prof_x=np.where(a<.72,U/.72*wd_,np.sign(U)*(wd_+.05*(a-.72)/.28));prof_z=np.where(a<.72,top-(top-wall)*(a/.72),wall*(1-(a-.72)/.28));sag=.10*np.sin(np.pi*np.clip(a/.72,0,1))*np.sin(np.pi*V)+.07*np.sin(np.pi*V)*(1-a);fold=.018*np.sin(V*46+seed)*np.clip(a-.1,0,1)+.02*np.sin(U*9+V*7+seed)
        PX=prof_x+np.sign(U)*fold;PZ=prof_z-sag+fold*.3;PY=(V-.5)*Lx;grid('te',cx+PX*c-PY*s,cy+PX*s+PY*c,PZ,cv)
        for e in(-1,1): # end walls; the front one stands open
            for sd in(-1,1):
                q=np.linspace(0,1,30);w=np.linspace(0,1,24);Q,Wz=np.meshgrid(q,w);xo=np.where(True,wd_+.02,0);g=open_ if e<0 else 0.;inner=g*(1-Wz)*.9;X_=inner+(xo-inner)*Q;Zt=np.where(X_<wd_,top-(top-wall)*X_/wd_,wall);Z_=Wz*np.maximum(Zt-.02,0);X_=X_*sd;Y_=e*(Lx/2-.02)+.05*np.sin(Q*14+seed)*(1-Wz)*(e)-(.35*g*(1-Q)*(1-Wz) if e<0 else 0);grid('en',cx+X_*c-Y_*s,cy+X_*s+Y_*c,Z_,cv)
        for e in(-1,1):rod(T((0,e*Lx/2,0)),T((0,e*Lx/2,top+.12)),.03);rod(T((0,e*Lx/2,top+.05)),T((0,e*(Lx/2+1.7),0)),.006)
        for e in(-1,-.33,.33,1):
            for sd in(-1,1):rod(T((sd*wd_,e*Lx/2,wall)),T((sd*(wd_+.9),e*Lx/2,0)),.005)
        light('POINT',T((.1,-.2,1.25)),(0,0,0),lamp,(1.,.62,.28),.09)
        # table and shapes inside catch the light
        for k in range(3):bpy.ops.mesh.primitive_cube_add(size=1,location=T((-.9+k*.75,.9,.35)));o=bpy.context.object;o.scale=(.55,.4,.7*(1-.2*k));o.rotation_euler=(0,0,rot+k*.2);o.data.materials.append(pole)
    tent(-1.9,7.2,.42,lamp=150,seed=2);tent(3.6,9.6,-.30,lamp=105,seed=5);tent(-7.6,12.5,.2,lamp=70,seed=9,open_=.2);tent(10.2,15,-.5,lamp=50,seed=4,open_=.2)
    # a table with a lantern and trays of finds in front
    wood=noisy(pr('wood',(.2,.13,.08),.7),(.12,.075,.04),(.24,.16,.09),6,.2,.003)
    def box(at,s,m,r=0):bpy.ops.mesh.primitive_cube_add(size=1,location=at);o=bpy.context.object;o.scale=s;o.rotation_euler=(0,0,r);o.data.materials.append(m)
    tx,ty=1.0,5.0;box((tx,ty,.74),(1.5,.72,.035),wood,.12)
    for a in(-1,1):
        for b in(-1,1):rod((tx+a*.66,ty+b*.28+a*.08,0),(tx+a*.62,ty+b*.28+a*.08,.73),.02)
    for k in range(3):box((tx-.45+k*.36,ty-.08+k*.04,.785),(.30,.36,.05),pr('tray',(.42,.38,.30),.8),.12)
    lm=bpy.data.materials.new('lm');lm.use_nodes=True;lm.node_tree.nodes.clear();e=N(lm,'ShaderNodeEmission',Color=(1.,.66,.30,1),Strength=28.);o=N(lm,'ShaderNodeOutputMaterial');lm.node_tree.links.new(e.outputs[0],o.inputs[0]);bpy.ops.mesh.primitive_uv_sphere_add(radius=.045,location=(tx+.52,ty+.1,.92));q=bpy.context.object;q.scale=(1,1,1.4);q.data.materials.append(lm);dk=pr('dk',(.05,.05,.05),.4,1.);box((tx+.52,ty+.1,.79),(.13,.13,.07),dk);box((tx+.52,ty+.1,1.03),(.12,.12,.03),dk);light('POINT',(tx+.52,ty+.1,.94),(0,0,0),22,(1.,.62,.28),.06)
    for sx,sy,r in[(.15,4.4,.3),(1.9,4.5,-.4),(2.3,5.5,.9)]:
        box((sx,sy,.46),(.42,.40,.03),pole,r)
        for a in(-1,1):rod((sx-.18*a,sy-.17,0),(sx+.18*a,sy-.17,.46),.012);rod((sx-.18*a,sy+.17,0),(sx+.18*a,sy+.17,.46),.012)
    # acacias against the sky
    bark=pr('bark',(.03,.024,.018),1.);leaf=pr('leaf',(.020,.026,.014),1.)
    for ax,ay,sz in[(-17,26,1.25),(15,34,1.4),(27,45,1.5)]:
        rod((ax,ay,-.2),(ax+.3*sz,ay,2.7*sz),.13*sz,bark)
        for k in range(9):
            a=k*.7;R=(1.2+1.5*rng.random())*sz;p=(ax+.3*sz+math.cos(a)*R,ay+math.sin(a)*R,(4.0+rng.random()*.5)*sz);rod((ax+.3*sz,ay,2.6*sz),p,.05*sz,bark)
        vv=[];ff=[]
        for k in range(5200):
            a=rng.random()*6.28;R=math.sqrt(rng.random())*3.4*sz;z=(4.35+.55*(1-(R/(3.4*sz))**2)+rng.normal()*.13)*sz
            if noise.noise(Vector((math.cos(a)*R*1.1,math.sin(a)*R*1.1,ax)))<-.18:continue
            c0=np.array([ax+.3*sz+math.cos(a)*R,ay+math.sin(a)*R,z]);d=rng.normal(size=(3,3))*.085*sz;i=len(vv);vv+=list(c0+d);ff.append((i,i+1,i+2))
        ob('lf',vv,ff,leaf,False)
    light('SUN',(-3,-4,6),(0,0,0),.09,(.55,.70,1.),.01)
    camera((.2,-1.6,1.55),(.35,7.,2.35),25,7.,4.)
def written(m,wide,lines,font,size=None,seed=0): # a height picture of signs cut into a tablet: 1 is deepest
    from PIL import Image,ImageDraw,ImageFont
    hi=int(wide*m);im=Image.new('L',(wide,hi));d=ImageDraw.Draw(im);step=hi/(len(lines)+.5);f=ImageFont.truetype(font,int(step*.80));edge=wide*.045
    for r,l in enumerate(lines):
        L=[f.getlength(c) for c in l];gap=(wide-2*edge-sum(L))/(len(l)-1);x=edge
        for c,w in zip(l,L):d.text((x,step*(r+.78)),c,255,f,anchor='lm');x+=w+gap
        d.line([(edge*.6,step*(r+1.27)),(wide-edge*.6,step*(r+1.27))],fill=70,width=max(1,wide//700))
    return np.asarray(im,np.float32)/255
def wedges(h,w,rows,seed): # rows of pressed wedges that look like writing and say nothing
    r=np.random.default_rng(seed);z=np.zeros((h,w),np.float32);step=h/(rows+.6);k=step/40
    def wedge(x,y,a,L,s):
        c,sn=math.cos(a),math.sin(a);p=[(0,-s),(0,s),(s*1.5,s*.28),(L,0),(s*1.5,-s*.28)];q=np.array([(x+u*c-v*sn,y+u*sn+v*c) for u,v in p]);t=np.zeros_like(z);cv2.fillPoly(t,[np.round(q*16).astype(np.int32)],1.,cv2.LINE_AA,4);np.maximum(z,t,out=z)
    for i in range(rows):
        y0=step*(i+.8);x=w*.05+r.random()*w*.02;end=w*(.95 if i<rows-1 else .55)
        while x<end:
            b=(14+r.random()*16)*k;n=r.integers(3,8)
            for _ in range(n):
                kind=r.random();px=x+r.random()*b*.7;py=y0+(r.random()-.5)*20*k
                if kind<.45:wedge(px,py-8*k,math.pi/2,(17+r.random()*10)*k,3.4*k)
                elif kind<.88:wedge(px-3*k,py,0,(14+r.random()*14)*k,3.4*k)
                else:wedge(px,py,math.pi/4*(1 if r.random()<.5 else -1),9*k,5*k)
            x+=b+5*k
        if r.random()<.5:cv2.line(z,(int(w*.03),int(step*(i+1.3))),(int(w*.97),int(step*(i+1.3))),.35,max(1,int(k*1.2)))
    return z
def tray(n,X0,X1,Y0,Y1,scales,seed,hole=None): # earth, with a hole if asked
    xs=np.linspace(X0,X1,n);ys=np.linspace(Y0,Y1,int(n*(Y1-Y0)/(X1-X0)));XX,YY=np.meshgrid(xs,ys);ZZ=fb(*XX.shape,scales,seed);return XX,YY,(hole(XX,YY)+ZZ if hole else ZZ)
if which=='gold':
    import os
    G={k:chr(0x103A0+i) for i,k in enumerate('a i u k ku g gu x c j ji t tu d di du θ p b f n nu m mi mu y v vi r ru l s z š ç h'.split())}|{':':chr(0x103D0),'XŠ':chr(0x103CB)}
    DPH=['d-a-r-y-v-u-š : XŠ : v-z-r-k : XŠ : XŠ-y-a-n-a-m : XŠ','d-h-y-u-v-n-a-m : vi-i-š-t-a-s-p-h-y-a : p-u-ç : h-x-a-m-n-i-š-i-y','θ-a-t-i-y : d-a-r-y-v-u-š : XŠ : i-m : x-š-ç-m : t-y : a-d-m','d-a-r-y-a-mi-i-y : h-c-a : s-k-i-b-i-š : t-y-i-y : p-r','s-u-gu-u-d-m : a-m-t : y-a-t-a : a : ku-u-š-a : h-c-a : h-i-d-u-v','a-m-t : y-a-t-a : a : s-p-r-d-a : t-y-m-i-y : a-u-r-m-z-d-a','f-r-a-b-r : h-y : m-θ-i-š-t : b-g-a-n-a-m : m-a-m','a-u-r-m-z-d-a : p-a-tu-u-v : u-t-a-m-i-y : vi-i-θ-m']
    lines=[[G[q] for q in ' - : - '.join(l.split(' : ')).replace(' ','').split('-')] for l in DPH];z=written(.62,2600,lines,os.environ['FONT']);z=cv2.GaussianBlur(z,(0,0),1.6)
    low=wedges(int(2600*.38),2600,5,3);z=np.vstack([z,cv2.GaussianBlur(low,(0,0),2)]);z=cv2.resize(z,(1700,1700),interpolation=cv2.INTER_AREA)
    BG.inputs[0].default_value=(.30,.36,.46,1);BG.inputs[1].default_value=.10
    gold=pr('gold',(1.,.68,.22),.24,1.);noisy(gold,(.93,.58,.16),(1.,.72,.27),14,.06,.0006);silver=noisy(pr('sil',(.78,.77,.74),.33,1.),(.42,.40,.37),(.82,.81,.78),9,.12,.0008)
    def tablet(m,at,rot,S_=.33,T_=.015,zz=z):
        n=zz.shape[0];t=np.linspace(-.5,.5,n);X,Y=np.meshgrid(t*S_,-t*S_);e=np.minimum(.5-np.abs(X/S_),.5-np.abs(Y/S_));Z=T_/2-zz*.0011-.004*np.exp(-e*S_/.0016)+fb(n,n,[(400,.0004),(120,.00015)],5);o=grid('tb',X,Y,Z,m);o.location=at;o.rotation_euler=rot
        a=S_/2;v=[(-a,-a),(a,-a),(a,a),(-a,a)];q=ob('sd',[(x,y,T_/2-.0038) for x,y in v]+[(x,y,-T_/2) for x,y in v],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(7,6,5,4)],m,False);q.location=at;q.rotation_euler=rot
    stone=noisy(pr('st',(.2,.19,.18),.75),(.11,.105,.10),(.30,.285,.26),16,.45,.0018)
    def slab(c,sz,rot=(0,0,0)):
        bpy.ops.mesh.primitive_cube_add(size=1,location=c);o=bpy.context.object;o.scale=sz;o.rotation_euler=rot;bpy.ops.object.transform_apply(scale=True);b=o.modifiers.new('b','BEVEL');b.width=.004;b.segments=3;o.data.materials.append(stone)
    for x in(-.225,.225):slab((x,0,-.03),(.055,.505,.16))
    for y in(-.225,.225):slab((0,y,-.03),(.395,.055,.16))
    slab((0,0,-.105),(.5,.5,.03));slab((.10,.47,.10),(.5,.07,.5),(-.32,.03,.10))
    tablet(silver,(-.012,-.014,-.072),(0,0,.09));tablet(gold,(.012,.014,-.038),(.05,.02,-.07))
    X,Y,Z=tray(1000,-1.6,1.6,-1.2,1.6,[(260,.035),(90,.014),(30,.006),(9,.002),(3,.0009)],7,lambda x,y:.02+.16*np.clip(np.maximum(np.abs(x),np.abs(y))-.36,0,.5)-.4*(np.maximum(np.abs(x),np.abs(y))<.255));grid('e',X,Y,Z-.02,noisy(pr('er',(.2,.14,.09),.95),(.10,.07,.045),(.25,.18,.115),7,.5,.006))
    light('AREA',(-1.0,.75,.62),(0,0,-.03),26,(1.,.70,.38),.10);light('AREA',(.9,-.4,1.1),(0,0,0),3.2,(.55,.72,1.),.8);light('AREA',(.1,1.1,1.0),(0,0,0),5,(1.,.86,.66),.5)
    camera((.05,-.50,.44),(.0,.0,-.035),44,.66,5.6) if W>H else camera((.03,-.52,.62),(.0,.02,-.03),46,.84,5.6)
if which in('clay','grain'):
    BG.inputs[0].default_value=(.34,.42,.55,1);BG.inputs[1].default_value=.35
    clay=[noisy(pr('c%d'%i,(.3,.2,.13),.85),tuple(v*.62 for v in c),c,30,.35,.0004) for i,c in enumerate([(.40,.27,.17),(.47,.33,.215),(.33,.22,.15),(.44,.29,.17)])]
    def piece(at,rot,Lx,Ly,T_,seed,rows,n=300,crack=0):
        a=np.linspace(-1,1,n);b=np.linspace(-1,1,int(n*Ly/Lx));U,V=np.meshgrid(a,b);p=4.5;rr=(np.abs(U)**p+np.abs(V)**p)**(1/p);R=np.maximum(np.maximum(np.abs(U),np.abs(V)),1e-6);k=R/np.maximum(rr,1e-6) # square to a soft pillow
        X=U*k*(1+.10*U*-1*0);Y=V*k*(1-.10*(U<0)*U*U);edge=R;dome=np.sqrt(np.clip(1-edge**9,0,1));z=wedges(int(len(b)*3),n*3,rows,seed);z=cv2.GaussianBlur(cv2.resize(z,(n,len(b)),interpolation=cv2.INTER_AREA),(0,0),max(.6,n/900))
        zt=T_/2*dome-z*.0011*np.clip((1-edge)*20,0,1)+fb(len(b),n,[(n/3,.00055),(n/12,.00010),(n/60,.00003)],seed+5)*dome;m=clay[seed%4];o=grid('tab',X*Lx/2,Y*Ly/2*-1,zt,m);o.location=at;o.rotation_euler=rot;q=grid('tb2',X*Lx/2,Y*Ly/2,-T_/2*dome,m);q.location=at;q.rotation_euler=rot
    soil=noisy(pr('soil',(.2,.14,.09),.96),(.105,.072,.046),(.26,.185,.12),40,.6,.002)
    X,Y,Z=tray(1500,-.6,.6,-.35,1.1,[(300,.022),(120,.010),(40,.004),(14,.0017),(5,.0008),(2.2,.0004)],12);grid('s',X,Y,Z,soil)
    hz=lambda x,y:Z[min(Z.shape[0]-1,max(0,int((y+.35)/1.45*Z.shape[0]))),min(Z.shape[1]-1,max(0,int((x+.6)/1.2*Z.shape[1])))]
    put=[]
    hero=(.0,.02) if which=='grain' else None
    if hero:piece((*hero,hz(*hero)+.020),(.34,-.04,.07),.062,.046,.017,11,7,1000);put.append((*hero,.05))
    tries=0
    while len(put)<(78 if which=='clay' else 60) and tries<6000:
        tries+=1;y=-.16+1.0*rng.random()**1.5;x=rng.normal()*(.16+.25*max(0,y+.1));L=.036+.030*rng.random();q=L*.62
        if any(math.hypot(x-a,y-b)<(q+c)*.74 for a,b,c in put):continue
        put.append((x,y,q));near=y<.25;piece((x,y,hz(x,y)+.004+.008*rng.random()),(.12+rng.normal()*.22,rng.normal()*.22,rng.normal()*.55),L,L*(.68+.12*rng.random()),.014+.006*rng.random(),int(rng.integers(1,9999)),int(rng.integers(4,8)),420 if near else 200)
    for _ in range(900):
        x,y=rng.uniform(-.5,.5),rng.uniform(-.3,1.0);r=.0012+.007*rng.random()**5
        if any(math.hypot(x-a,y-b)<c*.8+r for a,b,c in put):continue
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r,location=(x,y,hz(x,y)+r*.3));o=bpy.context.object;o.scale=(1,rng.uniform(.6,1),rng.uniform(.5,.9));o.rotation_euler=(0,0,rng.random()*6);o.data.materials.append(soil)
        for v in o.data.vertices:v.co*=1+.25*noise.noise(v.co*250+Vector((x*50,0,0)))
    light('SUN',(-3,1.1,1.5),(0,0,0),8.5,(1.,.80,.58),.012);S.view_settings.exposure=.45;light('AREA',(.6,-.5,.7),(0,0,0),2.0,(.6,.75,1.),.6)
    if which=='clay':camera((.02,-.34,.29),(.0,.03,.0),42,.45,6.) if W>H else camera((.0,-.36,.38),(.0,.03,.0),40,.54,6.)
    else:camera((.02,-.115,.135),(.012,.022,.016),62,.18,9.) if W>H else camera((.008,-.12,.17),(.001,.018,.014),58,.215,9.)
S.view_layers[0].use_pass_z=True
S.render.filepath=out;S.render.image_settings.file_format='PNG'
bpy.ops.render.render(write_still=True)
