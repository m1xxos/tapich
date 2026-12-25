"""Tapich mechanical design. Units mm, +X points to USB, Z up."""
from pathlib import Path
import cadquery as cq
import trimesh as tm
import numpy as np
import sys

OUT=Path(__file__).resolve().parents[1]/'models'
for folder in ('stl','glb','step','3mf'):
    (OUT/folder).mkdir(parents=True,exist_ok=True)
L,W,R=57,32,6
BAT=(27,20.5,6.2)
def box(x,y,z,l,w,h,r=0):
    part=cq.Workplane('XY').box(l,w,h,centered=(True,True,False))
    if r: part=part.edges('|Z').fillet(r)
    return part.translate((x,y,z))
def post(x,y,z,d,h):
    return cq.Workplane('XY').circle(d/2).extrude(h).translate((x,y,z))
# All dimensions in mm. USB points to +X, slider to -Y. The lid prints upside down.
def rib_y(x,width,points):
    return cq.Workplane('YZ',origin=(x-width/2,0,0)).polyline(points).close().extrude(width)


# Split below the switch plate. A straight pull loads the four rigid shoulders.
# Press the back button and translate the upper half toward USB before lifting.
SEAM,TOP,TRAVEL=16.5,21.8,4.6
PITCH,HOLE,GAUGE=20.4,13.80,1.5
CENTERS=(-PITCH/2,PITCH/2)
LIFT=TOP-19.5
LUGS=(-13.1,11.8)
# Offset the cell away from the switch saddle for straight drop-in access.
CELL_Y=1.15
# Start at 45 degrees for the first 0.51 mm, then blend into the wall.
# A full bottom fillet would start horizontal and strand the outer roads.
BEVEL=1.65
base=box(0,0,-1.2,L,W,SEAM+1.2,R).edges('<Z').chamfer(BEVEL)
join_z=BEVEL-1.2
base=base.edges(cq.selectors.BoxSelector((-L,-W,join_z-.01),(L,W,join_z+.01))).fillet(3.9)
base=base.cut(box(0,0,1.8,L-3.2,W-3.2,25,R-1.6).edges('<Z').fillet(1))
# A socket in the 1.6 mm end wall captures the 9 x 3.25 mm metal shell.
# Flare only the plug side. The PCB rests on rails and backs against two nibs.
base=base.cut(box(28,0,4.68,6,9.62,3.94).edges('|X').fillet(1.38))
base=base.cut(box(29,0,3.25,1.8,13.2,6.8).edges('|X').fillet(2.4))
# Closed slot, 1.90 mm of uninterrupted material above the lever.
base=base.cut(box(0,-15,11.70,4.8,5,2.9).edges('|Y').fillet(.25))
# Drop behind the front wall, then feed the SS12D00 lever outwards.
for side in (-1,1):
    base=base.union(box(side*5.25,-12.775,11.25,1.35,3.75,4.14,.25))
    for x in LUGS:
        # Entry and blind undercut share a continuous 0.8 mm outer skin.
        base=base.cut(box(x+TRAVEL,side*14.15,11.55,4.35,2.1,6,.22))
        base=base.cut(box(x+TRAVEL/2,side*14.15,11.55,TRAVEL+4.35,2.1,2.92,.22))
    # Single support on each side, interrupted only by the BAT lead exit.
    base=base.union(box(15.6,side*6.12,1.7,20.3,1.48,1.7,.32))
    if side==1:
        base=base.union(box(11,9.85,1.7,12,1.4,3.2,.35))
# Recessed button on the rear, with finger relief.
base=base.cut(box(0,15,11.35,6.48,4,2.38).edges('|Y').fillet(.58))
base=base.cut(box(0,16.3,10.25,10,1.9,4.8).edges('|Y').fillet(2.1))
# The switch flanges seat on the outside. Their own clips catch the underside.
panel=box(0,0,SEAM,L,W,TOP-SEAM,R).edges('>Z').fillet(2.4)
panel=panel.cut(box(0,0,14,L-3.4,W-3.4,TOP-GAUGE-14,R-1.7))
def apertures(blank,width):
    for x in CENTERS:
        blank=blank.cut(box(x,0,19,width,width,4))
    return blank
# Fine recessed outline surrounding both caps, clear of the bearing surfaces.
panel=panel.cut(box(0,0,TOP-.4,43.6,24.2,1,5.5).cut(box(0,0,TOP-.6,41.8,22.4,2,4.6)))
for side in (-1,1):
    for x in LUGS:
        panel=panel.union(rib_y(x,3.95,[(side*y,z) for y,z in
            [(12.62,20.55),(14.24,20.55),(14.24,14.30),(14.95,14.30),
             (14.95,12.58),(14.1,11.85),(12.62,11.85)]]))
# Broad, rounded stops above the cell leave room for the pack and keep it
# below solder tails. The PCB toe on the far edge limits tilt at the rear.
for x,y,l,w in ((-13,9.42,16,2.35),(-20.45,-8.8,3.9,3.1),(0,0,2.65,7)):
    panel=panel.union(box(x,y,8.85,l,w,11.65,.8).edges('<Z').fillet(.55))
panel=panel.union(box(7.7,8.92,5.18,3.8,1.98,15.34,.38))
# Retain the switch from above and behind. Clear both solder leads on slide.
panel=panel.union(box(-2.3,-12.5,15.48,13.8,2.85,5.05,.35))
panel=panel.union(box(0,-9.85,13.55,8.4,1.30,6.98,.22))
# Integral travel stop behind the press tab.
panel=panel.union(box(0,9.77,11.23,4.6,1.8,9.3,.32))
# Face-down printing builds the tooth from the top of the window down.
# Ramp in Z only. The two sides normal to the slide remain square.
TOOTH, PRESS = 16.25, 2.23
def locking_tab(deflection):
    def y(z):
        t=max(0,min(1,(20.3-z)/8.04))
        return 13.02-deflection*t*t*(3-t)/2
    path=[(y(z),z) for z in [20.6,19,18,17,16,15,14,13.4,12.26,11.8]]
    return rib_y(0,6.08,path+[(TOOTH-deflection,11.8),(TOOTH-deflection,12.26),
                 (y(13.4)+1.2,13.4),(y(14.5)+1.2,14.5)]+
                 [(y(z)+.85,z) for z in (16,17,18,19,20.6)])
blank=panel
panel=apertures(blank,HOLE)
lid=panel.union(locking_tab(0))
# Recess the solder area and fan out toward the slider edge. The open
# trough includes 2 mm of PCB travel during USB insertion. Floor >= 1.4.
base=base.cut(box(11.45,-3.35,.2,10.3,14.4,6,1.2).edges('<Z').fillet(.48))
base=base.cut(box(7.5,-9.6,1.05,10,2.35,5,.65).edges('<Z').fillet(.35))
base=base.union(box(20.1,-9.85,1.7,5.5,1.4,3.2,.35))
# One low cradle replaces the six cell stops and the two PCB backstops.
# The opening extends all the way to the wire channel on the slider side.
cradle=box(-10.7425,CELL_Y,1.7,31.815,24.1,2.7,3.8)
cradle=cradle.cut(box(-11.605,CELL_Y,1.6,27.64,21.2,3.5,1.95))
cradle=cradle.cut(box(-2.2,-11.2,1.6,20.4,10,3.5,1))
cradle=cradle.edges('>Z').fillet(.3)
base=base.union(cradle)
# Rear edge stops take the insertion load from the USB cable.
for y in (-5.6,5.6):
    base=base.union(box(4.5,y,1.7,1.55,2.4,2.96,.28))
# Shelf grows from the wall at 45 degrees and leaves a wire passage below.
base=base.union(rib_y(0,9.6,[(-14.65,7.6),(-14.65,10.96),(-10.68,10.96),
                             (-10.68,10),(-13.08,7.6)]))
# Two low lips hold the seated switch until the lid is on. The 45-degree
# underside continues the existing shelf with no new bridge or printed part.
for x in (-3.55,3.55):
    base=base.union(rib_y(x,1.35,[(-12.2,9.05),(-12.2,10.96),(-10.49,10.96),
        (-10.49,11.32),(-9.85,11.32),(-9.6,11.07),(-9.6,10.40),(-10.95,9.05)]))
# Seeed XIAO ESP32-C6 v1.0 KiCad. USB points along X, Y opposes KiCad Y.
# TP9 VBAT and TP10 GND, both 2.032 x 1.016 mm.
px=16+102.87-108.4612
py=72.876-71.0946
ny=72.876-73.6346
def lead(points,radius=.5):
    # Round polyline corners with tangent arcs before sweeping the insulation.
    pts=[cq.Vector(*p) for p in points]
    edges=[]
    start=pts[0]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        u,v=(a-b).normalized(),(c-b).normalized()
        d=min(1.65,.45*(a-b).Length,.45*(c-b).Length)
        first,last=b+u*d,b+v*d
        edges.append(cq.Edge.makeLine(start,first))
        edges.append(cq.Edge.makeTangentArc(first,-u,last))
        start=last
    edges.append(cq.Edge.makeLine(start,pts[-1]))
    path=cq.Wire.assembleEdges(edges)
    return cq.Workplane(cq.Plane(pts[0],normal=pts[1]-pts[0])).circle(radius).sweep(path)

power={
    'PadPlus':box(px,py,1.4,2.5,1.65,2,.52),
    'PadMinus':box(px,ny,1.4,2.5,1.65,2,.52),
    'WirePlus':lead([(px+1.25,py,2.35),(13.5,py,2.35),(13.5,-10.25,2.35),
                     (13.5,-10.25,12.55),(13.5,-8.05,12.55),(2,-8.05,12.55),(2,-10.75,12.55)]),
    'WireMinus':lead([(px,ny-.825,2.35),(px,-9.72,2.35),(3.85,-9.72,2.35),
                      (3.85,-9.72,4.35),(3.85,-7.42,4.35),(1.85,-7.42,4.35)]),
    'WireCell':lead([(1.85,-7.42,6.85),(3.85,-7.42,6.85),(3.85,-11.55,6.85),
                     (-10.65,-11.55,6.85),(-10.65,-11.55,12.6),(-10.65,-8,12.6),
                     (0,-8,12.6),(0,-10.75,12.6)])
}

# Hollow rounded key crown. Stem cavity starts at Z=0, stop at 3.8.
GAPS=(1.25,1.35,1.45,1.55)
DEFAULT_GAP=1.35

def socket(gap):
    # Split the receiver on Y. A short flared entry guides the MX stem;
    # the remaining 3.3 mm of straight wall provides the fit.
    stem=post(0,0,0,5.95,6.25)
    for a,b in [(4.25,gap),(gap,7)]:
        slot=box(0,0,-.1,a,b,3.9)
        entry=(cq.Workplane('XY').rect(a+.42,b+.42)
               .workplane(offset=.5).rect(a,b).loft(ruled=True))
        stem=stem.cut(slot.union(entry))
    return stem

def bear_face(face,floor):
    # Round ears merge into the outline. Keep the centre printable as one island.
    def head(inset):
        shape=(cq.Workplane('XY').center(0,-.62)
               .ellipse(6.52-inset,5.72-inset).extrude(1).translate((0,0,floor)))
        for side in (-1,1):
            shape=shape.union(post(side*4.28,3.98,floor,4.68-2*inset,1))
        return shape
    face=face.cut(head(0).cut(head(.9)))
    for side in (-1,1):
        face=face.cut(post(side*2.85,.30,floor,1.65,1))
    # A softly triangular nose with a two-lobed smile.
    nose=(cq.Workplane('XY').polyline([(-1.78,-.66),(1.78,-.66),(0,-2.67)])
          .close().extrude(1).edges('|Z').fillet(.48))
    mouth=box(0,-2.38,0,.9,1.18,1)
    for x in (-1.12,1.12):
        arc=post(x,-2.46,0,3.18,1).cut(post(x,-2.46,-.1,1.38,1.2))
        mouth=mouth.union(arc.intersect(box(x,-3.96,0,4,3,1)))
        mouth=mouth.union(post(x+(1.14 if x>0 else -1.14),-2.46,0,.9,1))
    return face.cut(nose.union(mouth).translate((0,0,floor)))

def key(gap=DEFAULT_GAP, *, plain=False, bear=False):
    outer=box(0,0,-1.6,18.8,20.3,8.6,4.35).edges('>Z').fillet(2.4).edges('<Z').fillet(.55)
    cavity=box(0,0,-4,16.7,18.2,9.4,2.55).edges('>Z').fillet(1.65)
    face=outer.cut(cavity).union(socket(gap))
    if plain:
        return face
    # Four layers of engraving at 0.16 mm, leaving 0.96 mm over the cavity.
    floor=7-.64
    if bear:
        return bear_face(face,floor)
    outline=(cq.Workplane('XY').moveTo(-1.35,3.8)
        .threePointArc((0,3.93),(1.35,3.8))
        .threePointArc((4.25,5.25),(5.85,1.95))
        .threePointArc((6.6,-.9),(5.15,-3.35))
        .threePointArc((0,-5),(-5.15,-3.35))
        .threePointArc((-6.6,-.9),(-5.85,1.95))
        .threePointArc((-4.25,5.25),(-1.35,3.8)).close().val())
    inner=outline.offset2D(-.85)[0]
    groove=cq.Solid.extrudeLinear(outline,[inner],cq.Vector(0,0,1))
    face=face.cut(groove.translate((0,0,floor)))
    for x in (-3.55,3.55):
        face=face.cut(post(x,2.77,floor,1.85,1))
    smile=(cq.Workplane('XY').moveTo(-3.48,-1.05)
           .threePointArc((0,-2.62),(3.48,-1.05))
           .threePointArc((3.45,-.4),(2.80,-.43))
           .threePointArc((0,-1.68),(-2.80,-.43))
           .threePointArc((-3.45,-.4),(-3.48,-1.05)).close().extrude(1))
    return face.cut(smile.translate((0,0,floor)))
coupon=box(0,0,5,36,8,1.6,1)
for x,g in zip((-13.5,-4.5,4.5,13.5),GAPS):
    coupon=coupon.union(socket(g).translate((x,0,0)))
coupon=coupon.cut(post(-16.8,3.8,4,2.1,4))
def mesh(part):
    v,f=part.val().tessellate(.025,.12)
    m=tm.Trimesh(np.array([p.toTuple() for p in v]),np.array(f))
    m.update_faces(m.nondegenerate_faces())
    assert m.is_volume, (m.is_watertight,m.volume)
    return m
def switch(x):
    return box(0,-12.55,11.1,8.6,3.6,4.2,.25).union(box(x,-15.7,12.2,1.8,3,2,.25))

def export_variant(style):
    suffix='' if style=='frog' else '-'+style
    options=dict(plain=style=='plain',bear=style=='bear')
    cap=key(**options)
    assembly=cq.Assembly(name='Tapich')
    scene=tm.Scene()
    printbed=tm.Scene()
    solids={}
    def add(name,part,color):
        assert part.val().isValid() and len(part.solids().vals())==1,name
        m=mesh(part)
        m.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(baseColorFactor=tm.visual.color.hex_to_rgba(color)))
        scene.add_geometry(m,node_name=name,geom_name=name)
        assembly.add(part,name=name,color=cq.Color(*[int(color[i:i+2],16)/255 for i in (1,3,5)]))
        solids[name]=part
    add('Shell',base,'#22483f')
    add('Plate',lid,'#639980')
    add('LiPo',box(-11.65,CELL_Y,2.25,*BAT,1.6).edges('not |Z').fillet(.7),'#bdc6ca')
    pcb=box(16,0,3.4,20.955,17.78,1.6,1.905)
    # Pin row and button positions from the Seeed v1.0 PCB, with simplified
    # plated holes. Keep the component envelopes separate in the assembly.
    for sign in (-1,1):
        for i in range(7):
            x=8.3165+i*2.54
            pcb=pcb.cut(post(x,sign*7.62,3.2,1.02,2.2))
            pcb=pcb.cut(post(x,sign*8.89,3.2,1.18,2.2))
    add('XIAO',pcb,'#164644')
    for button,y in [('Reset',6.582),('Boot',-6.5752)]:
        add(button,box(25.3948,y,5,1.6,2.6,.53,.2),'#b2babb')
    add('RF',box(13,0,5.0,11.4,12,1.8,.7),'#b2babb')
    add('USB',box(24.4,0,5.0,7.6,9,3.25).edges('|X').fillet(1.35).cut(box(26,0,5.34,7,8.35,2.55).edges('|X').fillet(1.1)),'#d7dcdf')
    add('Slider',switch(1),'#373944')
    for side,x in enumerate(CENTERS):
        tag=str(side)
        mx=box(x,0,14.5,13.8,13.8,5,.7).union(box(x,0,19.5,15.6,15.6,1.3,.8))
        mx=mx.union(box(x,0,20.8,13.4,13.4,4.9,1).edges('>Z').chamfer(.65))
        mx=mx.union(post(x,0,11,4,3.6))
        for dx,dy in ((-3.81,2.54),(2.54,5.08)):
            mx=mx.union(post(x+dx,dy,10.8,1,4))
        # Flexible lips shown seated, with 0.1 mm clearance below the plate.
        for side in (-1,1):
            mx=mx.union(rib_y(x,4,[(side*y,z) for y,z in
                [(6.6,15.6),(7.54,17.35),(7.54,17.9),(6.6,17.9)]]))
        mx=mx.cut(post(x,0,20.91,6.4,6))
        stem=box(x,0,25.1,4,1.14,5.5).union(box(x,0,25.1,1.14,4,5.5))
        add('Stem'+tag,stem.translate((0,0,LIFT)),'#d2653b')
        add('MX'+tag,mx.translate((0,0,LIFT)),'#373741')
        add('Key'+tag,cap.translate((x,0,26.8+LIFT)),'#d8eeba')
    for name,obj in power.items():
        add(name,obj,'#da9a33' if name.startswith('Pad') else '#252836' if name=='WireMinus' else '#ef352a')
    print('Checking assembly',suffix,flush=True)
    for i,(a,part) in enumerate(solids.items()):
        for b in list(solids)[i+1:]:
            assert part.intersect(solids[b]).val().Volume()<1e-5,(a,b)
    for i in ('0','1'):
        down=solids['Key'+i].translate((0,0,-4))
        assert solids['Stem'+i].translate((0,0,-4)).intersect(solids['MX'+i]).val().Volume()<1e-5
        assert down.intersect(lid).val().Volume()<1e-5
        assert down.intersect(solids['MX'+i]).val().Volume()<1e-5
    if not suffix:
        check_mount(solids)
    for name,part,x,y in [('base',base,0,0),('plate',lid,0,38),('key',cap,-12,79),('key2',cap,12,79),('fit',coupon,0,100)]:
        if name in ('plate','fit') or name.startswith('key'): part=part.rotate((0,0,0),(1,0,0),180)
        m=mesh(part)
        m.apply_translation([0,0,-m.bounds[0,2]])
        if name=='key' or (not suffix and name!='key2'):
            name+=suffix
            m.export(OUT/'stl'/(name+'.stl'))
            cq.exporters.export(part.translate((0,0,-part.val().BoundingBox().zmin)),str(OUT/'step'/(name+'.step')))
        m.apply_translation([x,y,0])
        printbed.add_geometry(m,geom_name=name,node_name=name)
    # Matched pairs are ready to print separately after choosing a fit.
    folder=OUT/'3mf/caps'
    folder.mkdir(exist_ok=True)
    for g in GAPS:
        pair=tm.Scene()
        variant=mesh(key(g,**options).rotate((0,0,0),(1,0,0),180))
        for i,x in enumerate((-11,11)):
            obj=variant.copy()
            obj.apply_translation([x,0,-obj.bounds[0,2]])
            pair.add_geometry(obj,geom_name=f'Key{i}',node_name=f'Key{i}')
        pair.export(folder/f'caps{suffix}-{g:.2f}.3mf')
    printbed.export(OUT/f'3mf/tapich{suffix}.3mf')
    assembly.export(str(OUT/f'step/tapich{suffix}.step'))
    scene.apply_transform(tm.transformations.rotation_matrix(-np.pi/2,[1,0,0]))
    scene.apply_scale(.001)
    scene.export(OUT/f'glb/tapich{suffix}.glb')
    print('Overall mm',scene.extents*1000)

def check_mount(parts):
    pressed=panel.union(locking_tab(PRESS))
    assert base.intersect(lid.translate((1,0,0))).val().Volume()>.3
    # Bound rigid play around the locked position in both horizontal
    # directions and upwards. Keep running clearance for actual assembly.
    for axis,limit in enumerate((.18,.16,.17)):
        for sign in ((1,) if axis==2 else (-1,1)):
            for offset in (-.02,.02):
                d=[0.,0.,0.]
                d[axis]=sign*(limit+offset)
                v=base.intersect(lid.translate(tuple(d))).val().Volume()
                assert (v<1e-5)==(offset<0),(d,v)
    # Even partly depressed and shifted inward by all the lateral play,
    # the tooth still blocks the opening stroke.
    for d in (0,.5,1.0):
        tooth=locking_tab(d).translate((.8,-.16,0))
        assert base.intersect(tooth).val().Volume()>.05
    # Each lug must catch when pulled upward, even with the lock depressed.
    for x in LUGS:
        for side in (-1,1):
            lug=box(x,side*14.5,12,4,2,4)
            assert base.intersect(pressed.translate((0,0,1))).intersect(lug).val().Volume()>.5
    assert panel.intersect(locking_tab(PRESS).intersect(box(0,12,11,8,7,5))).val().Volume()<1e-5
    for dx,dz in [(x,0) for x in np.linspace(0,TRAVEL,6)]+[(TRAVEL,z) for z in (1,3,6)]:
        moving=pressed.translate((float(dx),0,dz))
        for name in ('Shell','XIAO','RF','LiPo','Slider','WirePlus','WireCell'):
            v=moving.intersect(parts[name]).val().Volume()
            assert v<1e-5,(dx,dz,name,v)
    for i,x in enumerate(CENTERS):
        throat=box(x,0,17,13.8,13.8,10,.65)
        assert throat.intersect(lid).val().Volume()<1e-5
        assert parts['MX'+str(i)].translate((0,0,.4)).intersect(lid).val().Volume()>0
    # Sweep the solder envelopes through the USB slide and check a 3.2 mm pocket.
    for y in (py,ny):
        envelope=box(px-1,y,.21,4.5,1.65,3.19)
        assert base.intersect(envelope).val().Volume()<1e-5
    # Insert the connector first with the antenna end raised ~2 mm. Then
    # lower the board behind the stops. The enclosure must catch an axial pull.
    assert parts['USB'].translate((0,0,.7)).intersect(base).val().Volume()>.1
    assert parts['XIAO'].translate((-.30,0,0)).intersect(base).val().Volume()>.1
    for dx,angle in [(-2,6),(-1.5,6),(-1,6),(-.5,6),(0,6),(0,4),(0,2)]:
        for name in ('XIAO','USB','Boot','Reset','PadPlus','PadMinus'):
            edge=16+20.955/2
            body=parts[name].rotate((edge,0,3.4),(edge,1,3.4),angle).translate((dx,0,.1 if dx else 0))
            assert body.intersect(base).val().Volume()<1e-5,(dx,angle,name)
    # Full lever sweep in one envelope, including the limits of saddle play.
    sweep=box(0,-15.7,12.2,3.8,3,2,.25)
    for dx in (-.275,.275):
        for dz in (-.14,.18):
            assert sweep.translate((dx,0,dz)).intersect(base).val().Volume()<1e-5
    for end in (-1,1):
        slider=switch(end)
        assert slider.intersect(lid).val().Volume()<1e-5
        assert slider.translate((0,.6,0)).intersect(lid).val().Volume()>.1
        assert slider.translate((0,0,1)).intersect(base).val().Volume()>.1
        assert slider.translate((0,.6,-.14)).intersect(base).val().Volume()>.03
        for dy,dz in [(3.2,6),(3.2,3),(3.2,.30),(2,.30),(1,.30),(0,.30),(0,0),(0,-.14)]:
            inserted=slider.translate((0,dy,dz))
            for fixed in ('Shell','XIAO','LiPo'):
                assert inserted.intersect(parts[fixed]).val().Volume()<1e-5,(end,dy,dz,fixed)
    for dz in (1,5,10):
        assert parts['LiPo'].translate((0,0,dz)).intersect(base).val().Volume()<1e-5
    for i in ('0','1'):
        assert parts['MX'+i].translate((0,0,-3)).intersect(parts['LiPo']).val().Volume()<1e-5

def test_print():
    # A full-scale corner, printed in the same orientation as the shell.
    corner=base.intersect(box(-22,11,-1.2,17,14,4.2))
    mesh(corner.translate((20.75,-10,1.2))).export(OUT/'stl/edge-test.stl')
    # Same upright wall and shelf, with a flat foot for a short bridge test.
    sample=base.intersect(box(0,-12.8,9,12.4,8,8)).union(box(0,-12.5,9,12.4,7,1))
    assert sample.intersect(switch(1)).val().Volume()<1e-5
    mesh(sample.translate((0,12.5,-9))).export(OUT/'stl/switch-test.stl')
    for width in (13.85,14.00):
        alt=apertures(blank,width).union(locking_tab(0))
        obj=mesh(alt.rotate((0,0,0),(1,0,0),180))
        obj.apply_translation([0,0,-obj.bounds[0,2]])
        obj.export(OUT/'stl'/f'plate-{width:.2f}.stl')
    strip=box(0,0,0,55,18,GAUGE,1.6)
    for i,x in enumerate((-18,0,18)):
        w=(13.80,13.85,14.00)[i]
        strip=strip.cut(box(x,0,-1,w,w,4))
    strip=strip.cut(post(-26.8,0,-1,2.1,4))
    mesh(strip).export(OUT/'stl/mx-test.stl')
    # A short, full-scale section with one load-bearing lug and the real
    # latch. The extra foot keeps the thin wall stable on the print bed.
    crop=box(-5,14.2,9.55,24,6.94,14).union(box(0,10,9.55,7,3,14))
    foot=box(-5,12,9.55,24,7,1.42,.65)
    stripe=base.intersect(crop).union(foot)
    top=lid.intersect(crop)
    assert stripe.intersect(top).val().Volume()<1e-5
    trial=tm.Scene()
    for title,part,y in [('Rail',stripe,0),('Lock',top,13)]:
        if title=='Lock':
            part=part.rotate((0,0,0),(1,0,0),180)
        obj=mesh(part)
        assert len(part.solids().vals())==1
        obj.apply_translation([-obj.bounds[:,0].mean(),y-obj.bounds[:,1].mean(),-obj.bounds[0,2]])
        trial.add_geometry(obj,geom_name=title,node_name=title)
    trial.export(OUT/'3mf/lock-test.3mf')

if __name__=='__main__':
    styles=sys.argv[1:] or ['frog','plain','bear']
    if not set(styles)<={'frog','plain','bear'}:
        raise SystemExit('Expected frog, plain or bear')
    if 'frog' in styles:
        test_print()
    for style in styles:
        export_variant(style)
