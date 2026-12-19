"""Tapich mechanical design. Units mm, +X points to USB, Z up."""
from pathlib import Path
import cadquery as cq
import trimesh as tm
import numpy as np

OUT=Path(__file__).resolve().parents[1]/'models'
for folder in ('stl','glb','step','3mf'):
    (OUT/folder).mkdir(parents=True,exist_ok=True)
L,W,R=57,29,6
PITCH,HOLE=20,14.1
PLATE=18
BAT=(27,20.5,6.2)
def box(x,y,z,l,w,h,r=0):
    part=cq.Workplane('XY').box(l,w,h,centered=(True,True,False))
    if r: part=part.edges('|Z').fillet(r)
    return part.translate((x,y,z))
def post(x,y,z,d,h):
    return cq.Workplane('XY').circle(d/2).extrude(h).translate((x,y,z))
def ring(z,h):
    return box(0,0,z,53.35,25.35,h,4.2).cut(box(0,0,z-1,50.9,22.9,h+2,3))
base=box(0,0,0,L,W,PLATE,R).edges('<Z').fillet(2.9)
base=base.cut(box(0,0,1.8,L-3.2,W-3.2,20,R-1.6).edges('<Z').fillet(1))
# USB plug clearance and side slider slot
base=base.cut(box(28,0,3.0,6,13,6).edges('|X').fillet(1.7))
base=base.cut(box(0,-14,11,6,5,3.2).edges('|Y').fillet(.6))
# Two rails for bare XIAO, divider isolates the cell, ledge supports slider.
for y in (-7.3,7.3):
    base=base.union(box(16,y,1.7,19,2.4,1.4))
base=base.union(box(3.8,0,1.7,1.2,19,7.7))
base=base.union(box(0,-11.25,9.5,10,3.6,1))
lid=box(0,0,PLATE,L,W,1.5,R).edges('>Z').fillet(.8).union(ring(15.7,2.4))
for x in (-PITCH/2,PITCH/2):
    lid=lid.cut(box(x,0,14,HOLE,HOLE,8))
# Hollow rounded key crown. Stem cavity starts at Z=0, stop at 3.8.
def socket(gap):
    stem=post(0,0,0,5.55,7)
    for a,b in [(4.25,gap),(gap,4.25)]:
        stem=stem.cut(box(0,0,-.2,a,b,4))
    return stem

def key(gap=1.30):
    outer=box(0,0,-1.4,18.3,19.5,9.4,4.25).edges('>Z').fillet(4.1).edges('<Z').fillet(.55)
    cavity=box(0,0,-4,16.4,17.4,10.4,3.5).edges('>Z').fillet(3.2)
    face=outer.cut(cavity).union(socket(gap))
    for sign in (-1,1):
        x=sign*4.85
        brow=post(x,5.2,6.6,6.65,4.15).edges('>Z').fillet(2.45)
        eye=post(x,4.75,9.2,4.75,1.95).edges('>Z').fillet(.75)
        pupil=post(x,4.45,10.65,2.85,.85).edges('>Z').fillet(.3)
        face=face.union(brow).union(eye).union(pupil)
        face=face.cut(post(x-.4,4.85,11.22,.82,.6))
        face=face.cut(post(sign*1.35,.2,7.45,.95,1))
        cheek=cq.Workplane('XY').ellipse(1.25,.78).extrude(.9).translate((sign*5.45,-1.15,7.55))
        face=face.cut(cheek)
    smile=(cq.Workplane('XY').moveTo(-4.4,-3.05)
           .threePointArc((0,-4.8),(4.4,-3.05))
           .threePointArc((4.43,-2.43),(3.8,-2.4))
           .threePointArc((0,-3.9),(-3.8,-2.4))
           .threePointArc((-4.43,-2.43),(-4.4,-3.05)).close().extrude(1))
    return face.cut(smile.translate((0,0,7.45)))
cap=key()
coupon=box(0,0,5,27,8,1.6,1)
for x,g in zip((-9,0,9),(1.2,1.3,1.4)):
    coupon=coupon.union(socket(g).intersect(post(0,0,0,6,5.5)).translate((x,0,0)))
coupon=coupon.cut(post(-12.2,3.8,4,2.1,4))
assembly=cq.Assembly(name='Tapich')
scene=tm.Scene()
printbed=tm.Scene()
solids={}
def mesh(part):
    v,f=part.val().tessellate(.025,.12)
    m=tm.Trimesh(np.array([p.toTuple() for p in v]),np.array(f))
    m.update_faces(m.nondegenerate_faces())
    assert m.is_volume, (m.is_watertight,m.volume)
    return m
def add(name,part,color):
    assert part.val().isValid(),name
    m=mesh(part)
    # Split the paint regions for the viewer only. All printed relief is integral.
    if name.startswith('Key'):
        x,y,z=m.triangles_center.T
        x=x-(-10 if name=='Key0' else 10)
        z=z-26.8
        ex=np.abs(x)-4.85
        white=((ex**2+(y-4.75)**2<2.376**2)&(z>9.23))
        black=((ex**2+(y-4.45)**2<1.426**2)&(z>11.14))
        glint=((np.abs(x+.4)-4.85)**2+(y-4.85)**2<.411**2)&(z>11.2)
        dark=(black & ~glint) | np.isclose(z,7.45)
        blush=np.isclose(z,7.55)
        white=white & ~dark
        for label,mask,hexcolor in [('Ink',dark,'#17241e'),('Ivory',white,'#fffae8'),('Blush',blush,'#f77c69')]:
            patch=m.submesh([mask],append=True,repair=False)
            patch.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(baseColorFactor=tm.visual.color.hex_to_rgba(hexcolor)))
            scene.add_geometry(patch,node_name=label+name,geom_name=label+name)
        m.update_faces(~(white|dark|blush))
        m.remove_unreferenced_vertices()
    m.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(baseColorFactor=tm.visual.color.hex_to_rgba(color)))
    scene.add_geometry(m,node_name=name,geom_name=name)
    assembly.add(part,name=name,color=cq.Color(*[int(color[i:i+2],16)/255 for i in (1,3,5)]))
    solids[name]=part
add('Shell',base,'#f46b23')
add('Plate',lid,'#ff8538')
add('LiPo',box(-11.65,0,2.25,*BAT,1.6).edges('not |Z').fillet(.7),'#bdc6ca')
add('Tape',box(2.4,0,2.1,.9,19.7,6.5,.4),'#f8bc38')
add('XIAO',box(16,0,3.4,21,17.8,1.2,.7),'#164644')
add('RF',box(13,0,4.6,11.4,12,1.8,.7),'#b2babb')
add('USB',box(24.4,0,4.6,7.6,9,3.25).edges('|X').fillet(1.35).cut(box(26,0,4.94,7,8.35,2.55).edges('|X').fillet(1.1)),'#d7dcdf')
add('Slider',box(0,-11.1,10.5,8.6,3.4,4.2,.25).union(box(1,-14.2,11.6,1.8,3,2,.25)),'#373944')
for side,x in enumerate((-10,10)):
    tag=str(side)
    mx=box(x,0,14.5,13.8,13.8,5,.7).union(box(x,0,19.5,15.6,15.6,1.3,.8))
    mx=mx.union(box(x,0,20.8,13.4,13.4,4.9,1).edges('>Z').chamfer(.65))
    mx=mx.union(post(x,0,11,4,3.6))
    for dx in (-4,4): mx=mx.union(post(x+dx,4,10.8,1,4))
    mx=mx.cut(post(x,0,22.2,6.4,5))
    stem=box(x,0,25.1,4,1.14,5.5).union(box(x,0,25.1,1.14,4,5.5))
    add('Stem'+tag,stem,'#d2653b')
    add('MX'+tag,mx,'#373741')
    add('Key'+tag,cap.translate((x,0,26.8)),'#96cf54')
for i,(a,part) in enumerate(solids.items()):
    for b in list(solids)[i+1:]:
        assert part.intersect(solids[b]).val().Volume()<1e-5,(a,b)
for i in ('0','1'):
    down=solids['Key'+i].translate((0,0,-4))
    assert down.intersect(lid).val().Volume()<1e-5
    assert down.intersect(solids['MX'+i]).val().Volume()<1e-5
for name,part,x,y in [('base',base,0,0),('plate',lid,0,34),('key',cap,-12,62),('key2',cap,12,62),('fit',coupon,0,80)]:
    if name in ('plate','fit'): part=part.rotate((0,0,0),(1,0,0),180)
    m=mesh(part)
    m.apply_translation([0,0,-m.bounds[0,2]])
    if name!='key2':
        m.export(OUT/'stl'/(name+'.stl'))
        cq.exporters.export(part.translate((0,0,-part.val().BoundingBox().zmin)),str(OUT/'step'/(name+'.step')))
    m.apply_translation([x,y,0])
    printbed.add_geometry(m,geom_name=name,node_name=name)
printbed.export(OUT/'3mf/tapich.3mf')
assembly.export(str(OUT/'step/tapich.step'))
scene.apply_transform(tm.transformations.rotation_matrix(-np.pi/2,[1,0,0]))
scene.apply_scale(.001)
scene.export(OUT/'glb/tapich.glb')
print('Overall mm',scene.extents*1000)
