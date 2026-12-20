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
