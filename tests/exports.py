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
assert {'Key0','Key1','Shell','Plate','LiPo','XIAO'} <= set(model.geometry)
print('Assembly (mm)',model.extents*1000)
assert abs(tm.load_mesh('models/stl/base.stl').extents[0]-57)<.01
key=tm.load_mesh('models/stl/key.stl')
assert abs(key.extents[1]-19.5)<.01
assert abs(key.extents[2]-9.4)<.01
# The engraved contour, eyes and smile have four distinct, flat floors.
for mesh in (key,bed.geometry['key'],bed.geometry['key2']):
    floors=mesh.submesh([abs(mesh.triangles[:,:,2]-8.76).max(axis=1)<.001],append=True,repair=False)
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
