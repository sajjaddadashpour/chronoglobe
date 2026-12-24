#!/usr/bin/env python3
"""Bones for the Lucy story: OpenSim bone geometry (CC BY 3.0, through MyoSim, Apache 2.0), smoothed, thinned
and grouped into moving parts. Writes public/stories/lucy/bones.bin and bones.json.

    pip install --target PKGS myo_sim mujoco trimesh fast-simplification
    python3 tools/stories/bones.py PKGS/myo_sim

bones.bin holds, per part, 16-bit positions inside the box lo..hi, then 16-bit triangle corners.
Measurements that turn these modern bones into Lucy's or a chimpanzee's are in public/stories/lucy/story.mjs.
"""
import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import mujoco,numpy as np,trimesh
from myo_sim.build import compose as C
OUT=Path(__file__).resolve().parents[2]/'public/stories/lucy'
name='myofullbody';m=C.build_spec(name) if 'str' in str(C.build_spec.__annotations__) else C.build_spec(C.MODEL_REGISTRY[name])
m=m.compile() if hasattr(m,'compile') else m
d=mujoco.MjData(m);mujoco.mj_forward(m,d);kind=mujoco.mjtObj;G={}
for g in range(m.ngeom):
    if m.geom_type[g]!=mujoco.mjtGeom.mjGEOM_MESH: continue
    i=m.geom_dataid[g];v=m.mesh_vert[m.mesh_vertadr[i]:][:m.mesh_vertnum[i]];f=m.mesh_face[m.mesh_faceadr[i]:][:m.mesh_facenum[i]]
    G[mujoco.mj_id2name(m,kind.mjOBJ_GEOM,g)]=dict(v=v@d.geom_xmat[g].reshape(3,3).T+d.geom_xpos[g],f=f)
J={mujoco.mj_id2name(m,kind.mjOBJ_BODY,b):np.array([d.xpos[b][0],d.xpos[b][2],-d.xpos[b][1]]) for b in range(m.nbody)}
hand=[g for g in G if g.endswith(tuple(['_r','_l','capitate','distph','thumbprox'])) and any(k in g for k in ['lunate','scaph','pisi','triq','capit','trapez','mc','thumb','ph','hamate'])]
L=lambda s:[h for h in hand if h.endswith('_l')==(s=='l')]
P=dict(skull=(['hat_skull'],'head',6000,0),jaw=(['hat_jaw'],'head',2800,0),neck=(['hat_cervical'],'head',2500,0),
 ribs=(['torso_geom_13'],'chest',11000,0),sacrum=(['sacrum_geom_1'],'pelvis',0,1))
for i in range(1,6):P[f'lumbar{i}']=([f'lumbar{i}_geom_1'],'chest',0,1)
for i in range(1,13):P[f'thoracic{13-i}']=([f'torso_geom_{i}'],'chest',0,1)
for s in 'rl':
    P.update({f'hip_{s}':([f'pelvis_{s}'],'pelvis',0,2),f'clavicle_{s}':([f'clavicle_{s}'],'chest',0,1),f'scapula_{s}':([f'scapula_{s}'],'chest',0,1),
     f'humerus_{s}':([f'humerus_{s}'],f'arm_{s}',0,1),f'ulna_{s}':([f'ulna_{s}'],f'fore_{s}',0,1),f'radius_{s}':([f'radius_{s}'],f'fore_{s}',0,1),f'hand_{s}':(L(s),f'fore_{s}',9000,0),
     f'femur_{s}':([f'femur_{s}'],f'thigh_{s}',0,1),f'patella_{s}':([f'patella_{s}'],f'shank_{s}',0,1),f'tibia_{s}':([f'tibia_{s}'],f'shank_{s}',0,1),f'fibula_{s}':([f'fibula_{s}'],f'shank_{s}',0,1),
     f'foot_{s}':([f'talus_{s}',f'foot_{s}',f'bofoot_{s}'],f'foot_{s}',5000,0)})
hr,hl=J['femur_r'],J['femur_l'];mid=(hr+hl)/2;mid[0]=(hr[0]+hl[0])/2
piv=dict(pelvis=mid,chest=J['lumbar5'],head=np.array([-.025,1.5,-.235]))
for s in 'rl':piv.update({f'arm_{s}':J[f'humerus_{s}'],f'fore_{s}':J[f'ulna_{s}'],f'thigh_{s}':J[f'femur_{s}'],f'shank_{s}':J[f'tibia_{s}'],f'foot_{s}':J[f'talus_{s}']})
blob=b'';meta=[]
for n,(gs,grp,target,sub) in P.items():
    ms=[]
    for g in gs:
        v=G[g]['v']
        ms.append(trimesh.Trimesh(np.c_[v[:,0],v[:,2],-v[:,1]],G[g]['f'],process=True))
    m=trimesh.util.concatenate(ms);m.merge_vertices(digits_vertex=5)
    m.update_faces(m.unique_faces()&m.nondegenerate_faces())
    for _ in range(sub):
        try:m=m.subdivide_loop(1)
        except ValueError:  # some source meshes are not closed: split evenly, then smooth without shrinking
            m=m.subdivide();m.merge_vertices(digits_vertex=5);v=np.array(m.vertices);e=m.edges_unique
            for _s in (.45,.45,-.3,.3):
                acc=np.zeros_like(v);cnt=np.zeros(len(v));np.add.at(acc,e[:,0],v[e[:,1]]);np.add.at(acc,e[:,1],v[e[:,0]]);np.add.at(cnt,e.ravel(),1);v=v+_s*(acc/np.maximum(cnt,1)[:,None]-v)
            m=trimesh.Trimesh(v,m.faces,process=False)
    if target and len(m.faces)>target:m=m.simplify_quadric_decimation(face_count=target)
    v=m.vertices-piv[grp];c=v.mean(0);ax=np.linalg.eigh(np.cov((v-c).T))[1][:,-1]
    if ax[1]<0:ax=-ax
    lo,hi=v.min(0),v.max(0);q=np.round((v-lo)/(hi-lo)*65535).astype('<u2');f=m.faces.astype('<u2')
    meta.append(dict(name=n,group=grp,nv=len(v),nf=len(f),lo=lo.round(5).tolist(),hi=hi.round(5).tolist(),axis=ax.round(3).tolist(),off=len(blob)));blob+=q.tobytes()+f.tobytes();blob+=b'\0'*(-len(blob)%4)
print(len(blob),"bytes",sum(x["nf"] for x in meta),"triangles")
(OUT/'bones.bin').write_bytes(blob);json.dump(dict(pivots={k:v.round(4).tolist() for k,v in piv.items()},parts=meta),(OUT/'bones.json').open('w'))
