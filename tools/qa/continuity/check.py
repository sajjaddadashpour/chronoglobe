#!/usr/bin/env python3
"""Temporal continuity check across consecutive snapshots: flags A-present/B-absent/C-present gaps and area jumps (>3x).
Usage: python3 tools/qa/continuity/check.py [--from Y] [--to Y] [--box x0,y0,x1,y1] [--json out]"""
import json,os,sys,argparse
from shapely.geometry import shape
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
a=argparse.ArgumentParser();a.add_argument('--from',dest='lo',type=int,default=-99999);a.add_argument('--to',dest='hi',type=int,default=99999);a.add_argument('--box');a.add_argument('--json')
o=a.parse_args();box=[float(x) for x in o.box.split(',')] if o.box else None
idx=[e for e in json.load(open(os.path.join(R,'public/data/index.json'))) if o.lo<=e['year']<=o.hi]
S=[]
for e in idx:
    A={}
    for f in json.load(open(os.path.join(R,'public/data',e['file'])))['features']:
        n=(f.get('properties') or {}).get('NAME')
        if not n or not f.get('geometry'):continue
        s=shape(f['geometry']).buffer(0);p=s.representative_point()
        if box and not(box[0]<=p.x<=box[2] and box[1]<=p.y<=box[3]):continue
        A[n]=A.get(n,0)+s.area
    S.append((e['year'],A))
gaps=[];jumps=[]
for i in range(1,len(S)-1):
    (ya,A),(yb,B),(yc,C)=S[i-1],S[i],S[i+1]
    for n in A:
        if n not in B and n in C:gaps.append({'name':n,'present':ya,'missing':yb,'back':yc,'area':round(A[n],1)})
for i in range(1,len(S)):
    (ya,A),(yb,B)=S[i-1],S[i]
    for n in A:
        if n in B and A[n]>5 and (B[n]>3*A[n] or B[n]*3<A[n]):jumps.append({'name':n,'from':ya,'to':yb,'a':round(A[n],1),'b':round(B[n],1)})
r={'gaps':gaps,'jumps':jumps}
if o.json:json.dump(r,open(o.json,'w'),indent=1,ensure_ascii=False)
print(len(gaps),'gaps',len(jumps),'area jumps')
for g in gaps:print(' gap',g)
