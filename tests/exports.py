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
key=tm.load_mesh('models/stl/key.stl')
assert abs(key.extents[1]-20.3)<.01
assert abs(key.extents[2]-8.6)<.01
# The engraved contour, eyes and smile have four distinct, flat floors.
for mesh in (key,bed.geometry['key'],bed.geometry['key2']):
    floors=mesh.submesh([abs(mesh.triangles[:,:,2]-7.96).max(axis=1)<.001],append=True,repair=False)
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

sample=tm.load_mesh('models/stl/mx-test.stl')
assert abs(sample.extents-[55,18,1.5]).max()<.01
for shift,width in zip((-18,0,18),(14.05,14.20,14.35)):
    # The long vertical faces of each aperture straddle its nominal centre.
    for side in (-1,1):
        x=shift+side*width/2
        assert sample.area_faces[abs(sample.triangles[:,:,0]-x).max(axis=1)<.001].sum()>19
for scene in (model,plainmodel):
    assert 'Deck' not in scene.geometry and len(scene.geometry)==20
    assert {'PadPlus','PadMinus','WirePlus','WireMinus','WireCell'} <= set(scene.geometry)
    assert abs(scene.extents*1000-[57,37.3,33.2]).max()<.01
lock=tm.load_scene('models/3mf/lock-test.3mf')
assert set(lock.geometry)=={'Rail','Lock'}
for layout in (lock,bed,plainbed):
    parts=layout.dump()
    for i,part in enumerate(parts):
        assert part.is_volume and abs(part.bounds[0,2])<.001
        for other in parts[:i]:
            a,b=part.bounds,other.bounds
            assert any(a[1,k]<b[0,k] or b[1,k]<a[0,k] for k in (0,1))
