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
assert 13 < key.extents[2] < 14
for side in (-1,1):
    assert any(y > 4 and x*side > 4 and z > 13 for x,y,z in key.vertices)
assert all(y > 4 and abs(x)>2 for x,y,z in key.vertices if z > 9.41)
