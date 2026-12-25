from pathlib import Path
import networkx as nx
import trimesh as tm

for path in Path('models/stl').glob('*.stl'):
    mesh=tm.load_mesh(path)
    print(path,mesh.extents)
    assert mesh.is_volume and nx.is_connected(nx.Graph(mesh.edges.tolist()))
bed=tm.load_scene('models/3mf/tapich.3mf')
assert len(bed.geometry)==5 and all(m.is_volume for m in bed.geometry.values())
model=tm.load_scene('models/glb/tapich.glb')
assert {'Key0','Key1','Shell','Plate','LiPo','XIAO','Boot','Reset'} <= set(model.geometry)
print('Assembly (mm)',model.extents*1000)
assert abs(tm.load_mesh('models/stl/base.stl').extents[0]-57)<.01
# Sample the actual exported contour at the centres of 0.15 mm layers.
# At 45 degrees the unsupported step is at most one layer height.
for name in ('base','edge-test'):
    part=tm.load_mesh(f'models/stl/{name}.stl')
    last=None
    for layer in range(24):
        z=.075+layer*.15
        section=tm.intersections.mesh_plane(part,[0,0,1],[0,0,z]).reshape(-1,3)
        extent=section[:,0].min(),section[:,1].max()
        if last is not None:
            for delta in (last[0]-extent[0],extent[1]-last[1]):
                assert -.001<=delta<=.152,(name,z,delta)
        last=extent
key=tm.load_mesh('models/stl/key.stl')
assert abs(key.extents[1]-20.3)<.01
assert abs(key.extents[2]-8.6)<.01
# The engraved contour, eyes and smile have four distinct, flat floors.
for mesh in (key,bed.geometry['key'],bed.geometry['key2']):
    floors=mesh.submesh([abs(mesh.triangles[:,:,2]-.64).max(axis=1)<.001],append=True,repair=False)
    assert nx.number_connected_components(nx.Graph(floors.edges.tolist()))==4

# Plain caps print face down. Both variants share the envelope and MX socket.
plain=tm.load_mesh('models/stl/key-plain.stl')
plainbed=tm.load_scene('models/3mf/tapich-plain.3mf')
plainmodel=tm.load_scene('models/glb/tapich-plain.glb')
assert len(plainbed.geometry)==5 and all(m.is_volume for m in plainbed.geometry.values())
assert abs(plainmodel.extents-model.extents).max()<1e-6
assert abs(key.extents-plain.extents).max()<.001
assert plain.volume>key.volume
for mesh in (plain,plainbed.geometry['key-plain'],plainbed.geometry['key2']):
    assert mesh.area_faces[mesh.triangles[:,:,2].max(axis=1)<.001].sum()>180
    assert abs(mesh.volume-plain.volume)<.01

for suffix,width in (('',13.80),('-13.85',13.85),('-14.00',14.00)):
    plate=tm.load_mesh(f'models/stl/plate{suffix}.stl')
    # Face-down top. Check the flat tip reaches the outside of the wall.
    for x in (-3.04,3.04):
        for z in (9.54,10.0):
            assert abs(plate.vertices-[x,-16.25,z]).max(axis=1).min()<.001
    for center in (-10.2,10.2):
        # Straight square MX socket with a 1.50 mm lip on all four corners.
        for dx in (-width/2,width/2):
            for dy in (-width/2,width/2):
                for z in (0,1.5):
                    assert abs(plate.vertices-[center+dx,dy,z]).max(axis=1).min()<.001
        for axis in (0,1):
            for side in (-1,1):
                pos=(center if axis==0 else 0)+side*width/2
                walls=abs(plate.triangles[:,:,axis]-pos).max(axis=1)<.001
                walls &= abs(plate.triangles_center[:,0]-center)<7.1
                assert plate.area_faces[walls].sum()>19,(suffix,center,axis,pos)
sample=tm.load_mesh('models/stl/mx-test.stl')
assert abs(sample.extents-[55,18,1.5]).max()<.01
for shift,width in zip((-18,0,18),(13.80,13.85,14.00)):
    # The long vertical faces of each aperture straddle its nominal centre.
    for side in (-1,1):
        x=shift+side*width/2
        assert sample.area_faces[abs(sample.triangles[:,:,0]-x).max(axis=1)<.001].sum()>19
for scene in (model,plainmodel):
    keys=sorted((scene.geometry[k].bounds[:,0] for k in ('Key0','Key1')),key=lambda b:b[0])
    assert abs(keys[1][0]-keys[0][1]-1.6)<.01,keys
    assert 'Deck' not in scene.geometry and len(scene.geometry)==20
    assert {'PadPlus','PadMinus','WirePlus','WireMinus','WireCell'} <= set(scene.geometry)
    assert abs(scene.extents*1000-[57,37.3,33.45]).max()<.01
lock=tm.load_scene('models/3mf/lock-test.3mf')
assert set(lock.geometry)=={'Rail','Lock'}
for layout in (lock,bed,plainbed):
    parts=layout.dump()
    for i,part in enumerate(parts):
        assert part.is_volume and abs(part.bounds[0,2])<.001
        for other in parts[:i]:
            a,b=part.bounds,other.bounds
            assert any(a[1,k]<b[0,k] or b[1,k]<a[0,k] for k in (0,1))


# Face-down sockets have two separate lobes on each open layer and a
# continuous axial opening to the end of the split.
def check_socket(obj, x, y, mouth, gap):
    for depth in (.2, .8, 2.4, 3.65):
        segments=tm.intersections.mesh_plane(obj,[0,0,1],[0,0,mouth-depth])
        lines=segments[:,:,:2]-[x,y]
        expected=gap+max(0,.5-depth)*.84
        for axis in (0,1):
            for side in (-1,1):
                edges=lines[abs(lines[:,:,axis]-side*expected/2).max(axis=1)<.002]
                assert len(edges)>0
        # The Y slot goes completely through the round boss.
        near=lines[abs(lines[:,:,1]).min(axis=1)<3]
        assert ((near[:,:,0].min(axis=1)>=expected/2-.002) |
                (near[:,:,0].max(axis=1)<=-expected/2+.002)).all(), depth

bear=tm.load_mesh('models/stl/key-bear.stl')
assert abs(bear.extents-plain.extents).max()<.001
bearbed=tm.load_scene('models/3mf/tapich-bear.3mf')
assert len(bearbed.geometry)==5 and all(m.is_volume for m in bearbed.geometry.values())
for cap in (bear,bearbed.geometry['key-bear'],bearbed.geometry['key2']):
    # Outline, eyes and joined nose/smile are four recessed regions.
    floor=cap.submesh([abs(cap.triangles[:,:,2]-.64).max(axis=1)<.001],append=True,repair=False)
    assert nx.number_connected_components(nx.Graph(floor.edges.tolist()))==4
    assert abs(cap.volume-bear.volume)<.01
for obj in (key,plain,bear):
    check_socket(obj,0,0,7,1.35)
gauge=tm.load_mesh('models/stl/fit.stl')
for i,gap in enumerate((1.25,1.35,1.45,1.55)):
    check_socket(gauge,-13.5+9*i,0,6.6,gap)
    for variant in ('caps','caps-plain','caps-bear'):
        pair=tm.load_scene(f'models/3mf/caps/{variant}-{gap:.2f}.3mf')
        assert len(pair.geometry)==2
        for obj in pair.dump():
            assert obj.is_volume and abs(obj.bounds[0,2])<.001
            check_socket(obj,obj.bounds[:,0].mean(),0,7,gap)
