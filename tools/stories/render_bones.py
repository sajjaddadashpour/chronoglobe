"""Render the bones for the film shots of Lucy's story with Blender (pip install bpy).

  python3 tools/stories/render_bones.py pelvis|ulna|found SIZE SAMPLES OUT_DIR

Writes r_<name>.png and r_<name>_z.exr (distance from the camera). The bones are the modern human
models in public/stories/lucy/bones.bin, reshaped to Lucy's proportions as in lucy/story.mjs.
"""
import bpy,json,struct,numpy as np,math,sys,random
from mathutils import Vector,Matrix,noise
which,size,samples,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4].rstrip('/')
import os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../public/stories/lucy/');d=json.load(open(D+'bones.json'));buf=open(D+'bones.bin','rb').read()
SH={'pelvis':[.93,.66,.7],'chest':[.72,.6,.72],'head':[.8,.8,.8],'arm':[.78,.76,.78],'fore':[.76,.77,.76],'thigh':[.72,.65,.72],'shank':[.7,.61,.7],'foot':[.72,.72,.7]}
PAR={'chest':'pelvis','head':'chest','arm_r':'chest','arm_l':'chest','fore_r':'arm_r','fore_l':'arm_l','thigh_r':'pelvis','thigh_l':'pelvis','shank_r':'thigh_r','shank_l':'thigh_l','foot_r':'shank_r','foot_l':'shank_l'}
FOUND=['jaw','ulna_r','humerus_r','humerus_l','ulna_l','sacrum','hip_l','femur_l','tibia_r','lumbar3','thoracic6','thoracic7','thoracic8','thoracic10','thoracic11']
sc=lambda n:np.array(SH[n[:-2] if n[-2:] in('_r','_l') else n]);pv={k:np.array(v) for k,v in d['pivots'].items()}
org={'pelvis':np.zeros(3)}
def o(n):
    if n not in org:q=PAR[n];org[n]=o(q)+(pv[n]-pv[q])*sc(q)
    return org[n]
cl=lambda x:np.clip(x,0,1)
def geo(p):
    q=np.frombuffer(buf,np.uint16,p['nv']*3,p['off']).reshape(-1,3).astype(float);f=np.frombuffer(buf,np.uint16,p['nf']*3,p['off']+p['nv']*6).reshape(-1,3)
    v=np.array(p['lo'])+q/65535*(np.array(p['hi'])-np.array(p['lo']));x,y,z=v.T.copy();n=p['name']
    if n.startswith('hip'):x=np.where(y>0,x+np.sign(x)*y*.5*cl((abs(x)-.045)/.07),x)
    if n=='jaw':z=z+cl((z-.06)/.08)*.03
    return np.stack([x,y,z],1)*sc(p['group'])+o(p['group']),f
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=samples;S.cycles.use_denoising=True;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.03;S.render.resolution_x=S.render.resolution_y=size;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.threads_mode='FIXED';S.render.threads=4
def N(m,t,**k):
    n=m.node_tree.nodes.new(t)
    for a,b in k.items():
        if a in n.inputs:n.inputs[a].default_value=b
        else:setattr(n,a,b)
    return n
def ramp(m,fac,stops):
    r=N(m,'ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position,e[0].color=stops[0][0],(*stops[0][1],1);e[1].position,e[1].color=stops[-1][0],(*stops[-1][1],1)
    for p,c in stops[1:-1]:q=e.new(p);q.color=(*c,1)
    m.node_tree.links.new(fac,r.inputs[0]);return r
def mat(name,stops,scale,rough,bump,fine,sss=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;L=m.node_tree.links;b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0];tc=N(m,'ShaderNodeTexCoord')
    a=N(m,'ShaderNodeTexNoise',Scale=scale,Detail=9.,Roughness=.62,Distortion=.6);L.new(tc.outputs['Object'],a.inputs['Vector']);r=ramp(m,a.outputs[0],stops)
    f=N(m,'ShaderNodeTexNoise',Scale=fine,Detail=8.,Roughness=.7);L.new(tc.outputs['Object'],f.inputs['Vector']);v=N(m,'ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',Scale=fine*.13);w=N(m,'ShaderNodeVectorMath',operation='ADD');nw=N(m,'ShaderNodeTexNoise',Scale=fine*.3,Detail=4.);L.new(tc.outputs['Object'],nw.inputs['Vector']);sv=N(m,'ShaderNodeVectorMath',operation='SCALE');sv.inputs['Scale'].default_value=3./fine;L.new(nw.outputs[1],sv.inputs[0]);L.new(tc.outputs['Object'],w.inputs[0]);L.new(sv.outputs[0],w.inputs[1]);L.new(w.outputs[0],v.inputs['Vector'])
    cr=ramp(m,v.outputs[0],[(0,(.35,.35,.35)),(.035,(1,1,1))]);mx=N(m,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');mx.inputs[0].default_value=.22 if sss else .0;L.new(r.outputs[0],mx.inputs[6]);L.new(cr.outputs[0],mx.inputs[7]);sp=ramp(m,f.outputs[0],[(.3,(.62,.58,.54)),(.6,(1,1,1))]);m2=N(m,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');m2.inputs[0].default_value=.8;L.new(mx.outputs[2],m2.inputs[6]);L.new(sp.outputs[0],m2.inputs[7]);L.new(m2.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough
    if sss:b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Radius'].default_value=(.004,.002,.001);b.inputs['Subsurface Scale'].default_value=1
    bp=N(m,'ShaderNodeBump',Strength=.55,Distance=bump);L.new(f.outputs[0],bp.inputs['Height']);b2=N(m,'ShaderNodeBump',Strength=.18 if sss else 0.,Distance=bump);L.new(cr.outputs[0],b2.inputs['Height']);L.new(bp.outputs[0],b2.inputs['Normal']);L.new(b2.outputs[0],b.inputs['Normal']);return m
bone=mat('bone',[(.30,(.17,.10,.055)),(.47,(.42,.29,.17)),(.60,(.62,.48,.31)),(.78,(.74,.62,.45))],26.,.55,.0012,420.,1)
def add(name,v,f,m,sub=2,T=None):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(q) for q in v],[],[tuple(int(i) for i in q) for q in f]);me.validate();ob=bpy.data.objects.new(name,me);S.collection.objects.link(ob);me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    if sub:
        w=ob.modifiers.new('w','WELD');w.merge_threshold=.0004;u=ob.modifiers.new('s','SUBSURF');u.levels=u.render_levels=sub;t=bpy.data.textures.new('n','CLOUDS');t.noise_scale=.011;t.noise_depth=5;q=ob.modifiers.new('d','DISPLACE');q.texture=t;q.strength=.0016;q.mid_level=.5;q.texture_coords='LOCAL'
    if T is not None:ob.matrix_world=T
    return ob
P={p['name']:p for p in d['parts']}
cam=bpy.data.cameras.new('c');C=bpy.data.objects.new('c',cam);S.collection.objects.link(C);S.camera=C
def look(eye,to,lens,f=None,foc=None,roll=0):
    C.location=eye;C.rotation_euler=(Vector(to)-Vector(eye)).to_track_quat('-Z','Y').to_euler();C.rotation_euler.rotate_axis('Z',roll);cam.lens=lens
    if f:cam.dof.use_dof=True;cam.dof.aperture_fstop=f;cam.dof.focus_distance=(Vector(foc or to)-Vector(eye)).length
def area(loc,to,size,power,col):
    l=bpy.data.lights.new('a','AREA');l.size=size;l.energy=power;l.color=col;ob=bpy.data.objects.new('a',l);ob.location=loc;ob.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(ob)
def world(col,k):
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0];b.inputs[0].default_value=(*col,1);b.inputs[1].default_value=k
UP=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1))) # y-up to z-up, facing -y
if which=='pelvis':
    a=math.radians(6)
    for n in ['hip_l','hip_r','sacrum','lumbar3','lumbar4','lumbar5','femur_l','femur_r']:
        v,f=geo(P[n]);
        if n.startswith('femur'):
            s=1 if n.endswith('r') else -1;piv=o('thigh_'+n[-1]);q=v-piv;c,sn=math.cos(a*s),math.sin(a*s);v=np.stack([q[:,0]*c-q[:,1]*sn,q[:,0]*sn+q[:,1]*c,q[:,2]],1)+piv
        add(n,v,f,bone,3,UP)
    world((.006,.007,.010),1);area((.65,-.35,.50),(0,0,-.02),.22,17,(1,.80,.58));area((-.8,.25,.25),(0,0,0),.4,15,(.50,.68,1));area((0,.7,.5),(0,0,0),.4,12,(1,.7,.45));area((0,-.9,-.3),(0,0,-.1),1.2,.8,(1,.85,.7))
    look((.34,-.95,.20),(0,.0,-.034),76,5.6,(.03,-.05,0));cam.shift_x=-.12
elif which=='ulna':
    v,f=geo(P['ulna_r']);y=v[:,1];top=y.max();L=y.max()-y.min();cut=top-L*.43
    # keep the elbow end: squash everything past the break into a rough broken face
    r=np.random.default_rng(4);v=v.copy();m=v[:,1]<cut;ctr=v[abs(v[:,1]-cut)<.01].mean(0);ang=np.arctan2(v[:,2]-ctr[2],v[:,0]-ctr[0]);far=np.minimum(1,(cut-v[:,1])/.05)
    v[m,1]=cut+.006*np.sin(ang[m]*2+1)+.003*np.sin(ang[m]*7)+far[m]*.004;v[m,0]=ctr[0]+(v[m,0]-ctr[0])*(1-far[m]);v[m,2]=ctr[2]+(v[m,2]-ctr[2])*(1-far[m])
    v-=v[~m].mean(0);R=Matrix.Translation((0,0,.0085))@Matrix.Rotation(math.radians(-28),4,'Z')@Matrix.Rotation(math.radians(90),4,'Y')@Matrix.Rotation(math.radians(70),4,'Y')@Matrix.Rotation(math.radians(-90),4,'X')
    R=Matrix.Translation((0,0,.0028))@Matrix.Rotation(math.radians(24),4,'Z')@Matrix(((0,1,0,0),(1,0,0,0),(0,0,-1,0),(0,0,0,1)))
    ob=add('ulna',v,f,bone,3,R)
    soil=mat('soil',[(.3,(.15,.10,.065)),(.5,(.27,.19,.125)),(.72,(.40,.30,.21))],14.,.95,.0012,260.);stone=mat('stone',[(.3,(.10,.075,.06)),(.5,(.24,.17,.12)),(.75,(.42,.33,.25))],38.,.85,.0008,300.)
    n=360;g=np.linspace(-.6,.6,n);V=[];rng=random.Random(2)
    for j in range(n):
        for i in range(n):
            q=Vector((g[i],g[j],0));h=noise.fractal(q*9,1,2,5)*.007+noise.fractal(q*55,1,2,4)*.0016+noise.fractal(q*2.2,1,2,3)*.02*min(1,q.length*3);h-=.004*math.exp(-(q.length/.05)**2);V.append((g[i],g[j],h-.004))
    F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)];add('ground',V,F,soil,0)
    pro=[]
    for k in range(7):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1,location=(9,9,9));b=bpy.context.object;sd=Vector((k*7.3,k*3.1,k*1.7));sq=Vector((1,rng.uniform(.65,.95),rng.uniform(.45,.75)))
        for w in b.data.vertices:
            u=w.co.normalized();w.co=Vector((u.x*sq.x,u.y*sq.y,u.z*sq.z))*(1+.28*noise.fractal(u*1.3+sd,1,2,3)+.07*noise.fractal(u*5+sd,1,2,3))
        for p in b.data.polygons:p.use_smooth=True
        b.data.materials.append(stone);pro.append(b.data);bpy.data.objects.remove(b)
    for k in range(5200):
        x,yy=rng.uniform(-.55,.55),rng.uniform(-.45,.6);r_=.0009+.0042*rng.random()**5+(.012*rng.random() if rng.random()<.012 else 0)
        along=Vector((x,yy,0));dx=Vector((math.cos(math.radians(24)),math.sin(math.radians(24)),0));al=along.dot(dx);off=(along-dx*al).length
        if abs(al)<.062 and off<.011+r_:continue
        z=noise.fractal(along*9,1,2,5)*.007+noise.fractal(along*2.2,1,2,3)*.02*min(1,along.length*3)-.004;b=bpy.data.objects.new('p',pro[k%7]);b.location=(x,yy,z+r_*.25);b.scale=(r_,)*3;b.rotation_euler=(rng.uniform(-.4,.4),rng.uniform(-.4,.4),rng.random()*6.3);S.collection.objects.link(b)
    sun=bpy.data.lights.new('s','SUN');sun.energy=5.2;sun.angle=.01;sun.color=(1,.80,.58);so=bpy.data.objects.new('s',sun);so.rotation_euler=(math.radians(62),0,math.radians(118));S.collection.objects.link(so);world((.45,.58,.80),.42)
    S.view_settings.exposure=.45;look((.03,-.25,.13),(.0,.006,.004),74,4.,(0,-.004,.006));cam.shift_x=-.11
elif which=='found':
    a=math.radians(6)
    cloth=mat('cloth',[(.3,(.012,.013,.016)),(.7,(.03,.032,.038))],9.,1.,.0006,900.)
    for n in FOUND:
        v,f=geo(P[n]);ht=v[:,2].copy();v=v.copy()
        if n in('femur_l',):
            piv=o('thigh_l');q=v-piv;c,sn=math.cos(-a),math.sin(-a);v=np.stack([q[:,0]*c-q[:,1]*sn,q[:,0]*sn+q[:,1]*c,q[:,2]],1)+piv
        sh=np.zeros(3)
        if n.startswith(('humerus','ulna')):sh[0]=(-.055 if n.endswith('r') else .055)
        if n=='jaw':sh[1]=-.02
        if n.startswith('thoracic'):sh[1]=(v[:,1].mean()-.2)*.35
        if n=='tibia_r':sh[1]=-.02
        v=v+sh;v[:,2]-=v[:,2].min()
        M=Matrix(((1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1)));add(n,v,f,bone,3,M)
    bpy.ops.mesh.primitive_plane_add(size=8,location=(0,-.05,0));bpy.context.object.data.materials.append(cloth)
    cy=.0;world((.02,.022,.028),1);area((-.9,.75,.75),(0,0,0),.35,44,(1,.84,.66));area((1.1,-.6,.6),(0,-.1,0),.7,14,(.55,.7,1))
    look((0,cy-.09,2.6),(0,cy-.09,0),88)
import time;t=time.time();S.render.image_settings.file_format='PNG';S.render.filepath=f'{OUT}/r_{which}.png';bpy.ops.render.render(write_still=True);print(which,'took',round(time.time()-t))
# the same view as distance from the camera, for the camera move
dm=bpy.data.materials.new('depth');dm.use_nodes=True;nt=dm.node_tree;nt.nodes.clear();cd=nt.nodes.new('ShaderNodeCameraData');em=nt.nodes.new('ShaderNodeEmission');out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(cd.outputs['View Z Depth'],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
S.view_layers[0].material_override=dm;S.cycles.samples=4;S.cycles.use_denoising=False;cam.dof.use_dof=False;S.render.resolution_x=S.render.resolution_y=768;S.view_settings.view_transform='Raw';S.view_settings.look='None';S.render.image_settings.file_format='OPEN_EXR';S.render.filepath=f'{OUT}/r_{which}_z.exr';bpy.ops.render.render(write_still=True)
