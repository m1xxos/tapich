"""Tapich mechanical design. Units mm, +X points to USB, Z up."""
from pathlib import Path
import cadquery as cq
import trimesh as tm
import numpy as np

OUT=Path(__file__).resolve().parents[1]/'models'
for folder in ('stl','glb','step','3mf'):
    (OUT/folder).mkdir(parents=True,exist_ok=True)
L,W,R=57,32,6
PITCH,HOLE=20,14.55
PLATE=22.5
LIFT=4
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

def rib_x(y,width,points):
    return cq.Workplane('XZ',origin=(0,y+width/2,0)).polyline(points).close().extrude(width)

base=box(0,0,-1.2,L,W,PLATE+1.2,R).edges('<Z').fillet(2.9)
base=base.cut(box(0,0,1.8,L-3.2,W-3.2,25,R-1.6).edges('<Z').fillet(1))
base=base.cut(box(28,0,3.0,6,13,6).edges('|X').fillet(1.7))
base=base.cut(box(0,-15,11.65,6,5,3.2).edges('|Y').fillet(.6))
lid=box(0,0,PLATE,L,W,3.6,R).edges('>Z').fillet(.8)
# Blind pockets on the slider wall. Rigid legs lean in so that the wall
# clears the rotating lid. The outer skin stays continuous (0.8 mm).
for x in (-13.9,13.9):
    base=base.cut(box(x,-14.1,11.55,5.7,2.2,2.8).edges('|Y').fillet(.38))
    lid=lid.union(rib_y(x,4.6,[(-10.0,22.7),(-8.34,22.7),(-12.15,13.3),
                              (-12.15,12.05),(-14.55,12.05),(-14.92,12.45),
                              (-14.92,13.56),(-13.94,13.56)]))
# Shallow finger recess and two release windows on the opposite wall.
base=base.cut(box(0,16.2,20.05,12,2.35,4).edges('|Y').fillet(1.7))
for x in (-13,13):
    base=base.cut(box(x,15,11.25,6.8,4,2.85).edges('|Y').fillet(.55))
    base=base.cut(box(x,16.3,10.8,7.8,1.8,3.8).edges('|Y').fillet(1))
for side in (-1,1):
    # End locators and depth stops for the electronics deck.
    lid=lid.union(box(side*25.85,0,19.6,1.5,13,3.1,.45))
    for x in (-20,-7,8,18):
        if side==1:
            lid=lid.union(box(x,10.48,11.25,2.5,1.8,11.5,.4))
        else:
            lid=lid.union(rib_y(x,2.5,[(-11.38,11.25),(-9.58,11.25),(-9.58,17),
                                      (-8.38,22.7),(-9.95,22.7),(-11.38,19)]))
        # Leave a continuous lane beside the cell for its insulated lead.
        sx=-14 if side==-1 and x==-7 else x
        base=base.union(box(sx,side*11.72,1.7,3.5,2.2,7.7,.45))
    # PCB slides toward the USB opening, between lateral guides.
    base=base.union(box(13,side*6.15,1.7,15,1.45,1.7))
    if side==1:
        base=base.union(box(11,9.85,1.7,12,1.4,3.2,.35))
    # Slider side cheeks, end fences and top stop. Terminals exit between fences.
    lid=lid.union(rib_y(side*5.2,1.3,[(-14,11.25),(-10,11.25),(-10,17),
                                     (-8.38,22.7),(-9.96,22.7),(-14,13.6)]))
    lid=lid.union(rib_y(side*3.93,1,[(-10.24,11.35),(-9.22,11.35),(-9.22,17),
                                     (-8.38,22.7),(-9.96,22.7),(-10.24,20.8)]))
# Recess the solder area and fan out toward the slider edge. The open
# trough includes 2 mm of PCB travel during USB insertion. Floor >= 1.4.
base=base.cut(box(11.45,-3.35,.2,10.3,14.4,6,1.2).edges('<Z').fillet(.48))
base=base.cut(box(7.5,-9.6,1.05,10,2.35,5,.65).edges('<Z').fillet(.35))
base=base.union(box(20.1,-9.85,1.7,5.5,1.4,3.2,.35))
# Low divider keeps the two insulated runs apart without crossing the PCB.
base=base.union(box(11.8,-5.7,.1,1,7.1,1.35,.45))
lid=lid.union(rib_y(0,9.5,[(-13.02,15.65),(-10.3,15.65),(-8.38,22.7),(-9.96,22.7)]))
# Removable insulating deck. Its feet straddle the module, not the solder joints.
deck=box(-3.55,0,9.4,45.3,24.6,1.6,2)
deck=deck.union(box(0,-12.45,9.4,11.8,3.3,1.6,.6))
for side in (-1,1):
    for x in (-20,8):
        deck=deck.union(box(x,side*12.7,9.4,4,2.8,1.6,.45))
    for x in (9,16):
        deck=deck.union(box(x,side*7.7,5.35,2.8,1.85,4.25,.3))
# The cross-wall acts as the PCB rear stop and the cell end stop.
deck=deck.union(box(3.83,0,2.15,2.4,13.8,7.45,.5))
# Leads leave at the open edges. Deck tabs limit horizontal motion against the shell.
deck=deck.union(box(-25.8,0,9.4,1.8,9,1.6,.4))
deck=deck.union(box(22.5,0,9.4,8.35,5,1.6,.55))
# Slots open to the edge so a wired switch never has to pass through a hole.
for x,w in ((13.25,4.0),(-10.65,3.8)):
    deck=deck.cut(box(x,-12.15,9,w,6.6,3,.95))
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
                      (3.85,-9.72,4.35),(3.85,-8.1,4.35),(1.85,-8.1,4.35)]),
    'WireCell':lead([(1.85,-7.85,6.85),(3.85,-7.85,6.85),(3.85,-11.55,6.85),
                     (-10.65,-11.55,6.85),(-10.65,-11.55,12.6),(-10.65,-8,12.6),
                     (0,-8,12.6),(0,-10.75,12.6)])
}

def mount(plate,centers):
    # The flange enters the wider underside pocket; only the neck passes through.
    for x in centers:
        plate=plate.cut(box(x,0,22,16.15,16.15,2.95,.45))
        plate=plate.cut(box(x,0,24,HOLE,HOLE,4,.5))
    span=max(centers)+10
    comb=box(0,-6.42,16.15,2*span,2.2,2.15,.45)
    if len(centers)==2:
        comb=comb.union(box(0,0,16.15,8.6,15,2.15,.4))
        # Deflection stop directly above the partition, clear of the battery.
        comb=comb.union(box(2.95,0,11.35,2.4,6,5.1,.45))
    for side in (-1,1):
        comb=comb.union(box(side*(span-2.2),0,16.15,4.4,15,2.15,.4))
        for y in (-4.65,4.65):
            # Lower bevel guides the comb past the square load-bearing shoulder.
            profile=[(.24,22.8),(1.22,22.8),(1.22,14.95),
                     (.24,14.95),(-.52,15.77),(-.52,16.0),(.24,16.0)]
            plate=plate.union(rib_x(y,4.4,[(side*(span+x),z) for x,z in profile]))
        for y in (-8.38,8.38):
            plate=plate.union(box(side*(span-.72),y,16.2,2.3,1.15,6.5,.2))
    # Relief for optional locating pins on five-pin switches.
    for x in centers:
        for dx in (-5.08,5.08):
            comb=comb.cut(post(x+dx,0,15,2.4,4))
    return plate,comb

rigid,keeper=mount(lid,(-PITCH/2,PITCH/2))
def catches(press):
    # Approximate the flexed arm with a displaced tip and a fixed root.
    result=rigid
    for x in (-13,13):
        arm=[(13.05,22.7),(14.08,22.7),(14.08-press,13.58),
             (14.92-press,13.82),(14.92-press,12.85),
             (14.08-press,11.75),(13.05-press,11.75)]
        result=result.union(rib_y(x,5.6,arm))
    return result
lid=catches(0)
sample,clip=mount(box(0,0,PLATE,24,20,3.6,1),(0,))
# Hollow rounded key crown. Stem cavity starts at Z=0, stop at 3.8.
def socket(gap):
    stem=post(0,0,0,5.55,7)
    for a,b in [(4.25,gap),(gap,4.25)]:
        stem=stem.cut(box(0,0,-.2,a,b,4))
    return stem

def key(gap=1.30, *, plain=False):
    outer=box(0,0,.9,18.3,19.5,7.1,4.25).edges('>Z').fillet(2.4).edges('<Z').fillet(.55)
    cavity=box(0,0,-4,16.4,17.4,10.4,3.5).edges('>Z').fillet(1.65)
    face=outer.cut(cavity).union(socket(gap))
    if plain:
        return face
    # Four layers of engraving at 0.16 mm, leaving 0.96 mm over the cavity.
    floor=8-.64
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
coupon=box(0,0,5,27,8,1.6,1)
for x,g in zip((-9,0,9),(1.2,1.3,1.4)):
    coupon=coupon.union(socket(g).intersect(post(0,0,0,6,5.5)).translate((x,0,0)))
coupon=coupon.cut(post(-12.2,3.8,4,2.1,4))
def mesh(part):
    v,f=part.val().tessellate(.025,.12)
    m=tm.Trimesh(np.array([p.toTuple() for p in v]),np.array(f))
    m.update_faces(m.nondegenerate_faces())
    assert m.is_volume, (m.is_watertight,m.volume)
    return m
# Separate printed release key. Its shoulders stop against the long wall.
# Print on the flat back with the two push pads pointing up.
opener=box(0,0,0,37,8,3.8,2.4).edges('<Z').fillet(.55)
for x in (-13,13):
    opener=opener.union(box(x,0,3.6,4.7,1.85,2.14,.55).edges('>Z').fillet(.18))

def export_variant(plain):
    suffix='-plain' if plain else ''
    cap=key(plain=plain)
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
    add('Shell',base,'#f46b23')
    add('Plate',lid,'#ff8538')
    add('LiPo',box(-11.65,0,2.25,*BAT,1.6).edges('not |Z').fillet(.7),'#bdc6ca')
    add('Deck',deck,'#83adc1')
    add('Keeper',keeper,'#f8bc38')
    add('XIAO',box(16,0,3.4,20.955,17.78,1.6,1.905),'#164644')
    add('RF',box(13,0,5.0,11.4,12,1.8,.7),'#b2babb')
    add('USB',box(24.4,0,5.0,7.6,9,3.25).edges('|X').fillet(1.35).cut(box(26,0,5.34,7,8.35,2.55).edges('|X').fillet(1.1)),'#d7dcdf')
    add('Slider',box(0,-12.55,11.1,8.6,3.6,4.2,.25).union(box(1,-15.7,12.2,1.8,3,2,.25)),'#373944')
    for side,x in enumerate((-10,10)):
        tag=str(side)
        mx=box(x,0,14.5,13.8,13.8,5,.7).union(box(x,0,19.5,15.6,15.6,1.3,.8))
        mx=mx.union(box(x,0,20.8,13.4,13.4,4.9,1).edges('>Z').chamfer(.65))
        mx=mx.union(post(x,0,11,4,3.6))
        for dx in (-4,4): mx=mx.union(post(x+dx,4,10.8,1,4))
        mx=mx.cut(post(x,0,22.2,6.4,5))
        stem=box(x,0,25.1,4,1.14,5.5).union(box(x,0,25.1,1.14,4,5.5))
        add('Stem'+tag,stem.translate((0,0,LIFT)),'#d2653b')
        add('MX'+tag,mx.translate((0,0,LIFT)),'#373741')
        add('Key'+tag,cap.translate((x,0,26.8+LIFT)),'#96cf54')
    for name,obj in power.items():
        add(name,obj,'#da9a33' if name.startswith('Pad') else '#252836' if name=='WireMinus' else '#ef352a')
    print('Checking assembly',suffix,flush=True)
    for i,(a,part) in enumerate(solids.items()):
        for b in list(solids)[i+1:]:
            assert part.intersect(solids[b]).val().Volume()<1e-5,(a,b)
    for i in ('0','1'):
        down=solids['Key'+i].translate((0,0,-4))
        assert down.intersect(lid).val().Volume()<1e-5
        assert down.intersect(solids['MX'+i]).val().Volume()<1e-5
    if not plain:
        check_mount(solids)
    for name,part,x,y in [('base',base,0,0),('plate',lid,0,38),('deck',deck,0,74),('keeper',keeper,0,100),('key',cap,-12,123),('key2',cap,12,123),('fit',coupon,0,141)]:
        if name in ('plate','fit','deck','keeper') or (plain and name.startswith('key')): part=part.rotate((0,0,0),(1,0,0),180)
        m=mesh(part)
        m.apply_translation([0,0,-m.bounds[0,2]])
        if name=='key' or (not plain and name!='key2'):
            name+=suffix
            m.export(OUT/'stl'/(name+'.stl'))
            cq.exporters.export(part.translate((0,0,-part.val().BoundingBox().zmin)),str(OUT/'step'/(name+'.step')))
        m.apply_translation([x,y,0])
        printbed.add_geometry(m,geom_name=name,node_name=name)
    if not plain:
        upgrade=tm.Scene()
        for name,y in [('base',0),('plate',0)]:
            obj=printbed.geometry[name].copy()
            obj.apply_translation([0,y,0])
            upgrade.add_geometry(obj,geom_name=name,node_name=name)
        keytool=mesh(opener)
        keytool.export(OUT/'stl/opener.stl')
        keytool.apply_translation([0,63,0])
        upgrade.add_geometry(keytool,geom_name='opener',node_name='opener')
        upgrade.export(OUT/'3mf/lid-upgrade.3mf')
    tool=mesh(opener)
    tool.apply_translation([0,154,0])
    printbed.add_geometry(tool,geom_name='opener',node_name='opener')
    printbed.export(OUT/f'3mf/tapich{suffix}.3mf')
    assembly.export(str(OUT/f'step/tapich{suffix}.step'))
    scene.apply_transform(tm.transformations.rotation_matrix(-np.pi/2,[1,0,0]))
    scene.apply_scale(.001)
    scene.export(OUT/f'glb/tapich{suffix}.glb')
    print('Overall mm',scene.extents*1000)

def check_opening(parts):
    # Discrete clearance test, not a spring stress or durability simulation.
    def clear(a,b,label):
        assert a.intersect(b).val().Volume()<1e-5,label
    def pose(part,angle,dy=0,dz=0):
        return part.rotate((0,-16,13.7),(1,-16,13.7),angle).translate((0,dy,dz))
    flex=catches(.86)
    keytool=opener.rotate((0,0,0),(1,0,0),90).translate((0,19.8,12.76))
    clear(keytool,base,'key depth')
    clear(keytool,flex,'key against depressed arms')
    assert keytool.intersect(lid).val().Volume()>1
    # At 24 degrees the rear tips clear the rim. Shift away from the
    # slider before lifting out. The two fixed hooks have no through holes.
    for angle,dy,dz in ([(a,0,0) for a in range(0,25,3)] +
                        [(24,.65,0),(24,1.3,0),(24,1.3,4),(24,1.3,9)]):
        cover=pose(flex if angle<18 else lid,angle,dy,dz)
        for k in ('Shell','Deck','Slider','WirePlus','WireCell'):
            clear(cover,parts[k],(k,angle,dy,dz))
        for k in ('Keeper','MX0','MX1'):
            moving=pose(parts[k],angle,dy,dz)
            for fixed in ('Shell','Deck','Slider','WirePlus','WireCell'):
                if moving.val().BoundingBox().zmin<parts[fixed].val().BoundingBox().zmax:
                    clear(moving,parts[fixed],(k,fixed,angle,dy,dz))

def check_mount(parts):
    check_opening(parts)
    # Check the insertion envelope from the wire side, not just the final pose.
    for x in (-10,10):
        shoulder=box(x,0,10,15.6,15.6,14.8,.8)
        neck=box(x,0,10,13.4,13.4,21,1)
        assert lid.intersect(shoulder.union(neck)).val().Volume()<1e-5
        for dx in (-5.08,5.08):
            assert keeper.intersect(post(x+dx,0,15,1.8,4)).val().Volume()<1e-5
        # The slots remain open to +Y even with insulated wires already attached.
        for dx in (-4,4):
            path=box(x+dx,6,12,2.6,10,6.45)
            assert keeper.intersect(path).val().Volume()<1e-5
    # In the relaxed position, the hooks must actually catch if pulled apart.
    assert base.intersect(lid.translate((0,0,1))).val().Volume()>1
    assert keeper.translate((0,0,-.8)).intersect(lid).val().Volume()>1
    assert clip.translate((0,0,-.8)).intersect(sample).val().Volume()>1
    assert sample.intersect(clip).val().Volume()<1e-5
    for part in ('MX0','MX1'):
        assert parts[part].translate((0,0,-.5)).intersect(keeper).val().Volume()>1
        assert parts[part].translate((0,0,.5)).intersect(lid).val().Volume()>1
    # Model the insertion order of the board, then the deck and slider.
    # Sweep the solder envelopes through the USB slide and check a 3.2 mm pocket.
    for y in (py,ny):
        envelope=box(px-1,y,.21,4.5,1.65,3.19)
        assert base.intersect(envelope).val().Volume()<1e-5
    # Open side slots admit leads with slack when lowering the deck.
    for x in (-10.65,13.5):
        assert deck.intersect(box(x,-12,9,2,4.7,3)).val().Volume()<1e-5
    for part in ('XIAO','RF','USB','PadPlus','PadMinus'):
        assert parts[part].translate((-2,0,0)).intersect(base).val().Volume()<1e-5
    assert parts['Slider'].translate((0,3.5,0)).intersect(base).val().Volume()<1e-5
    for part in ('Shell','XIAO','RF','USB','LiPo'):
        for dz in (1,4,8):
            assert deck.translate((0,0,dz)).intersect(parts[part]).val().Volume()<1e-5

def test_print():
    bed=tm.Scene()
    for name,part,y in [('mx-seat',sample,0),('mx-clip',clip,22)]:
        m=mesh(part.rotate((0,0,0),(1,0,0),180))
        m.apply_translation([0,0,-m.bounds[0,2]])
        m.export(OUT/'stl'/(name+'.stl'))
        m.apply_translation([0,y,0])
        bed.add_geometry(m,geom_name=name,node_name=name)
    bed.export(OUT/'3mf/mx-test.3mf')

test_print()
for plain in (False,True):
    export_variant(plain)
