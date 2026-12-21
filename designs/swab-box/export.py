"""生成打印朝向的毫米制 3MF 与闭合装配 STEP。"""
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from build123d import Pos, Rot, Mesher, export_step, import_step
from assembly import verify, assembly
from body import body
from lid import lid
from slider import slider

OUT = Path(__file__).parent/'output'


def mesh_check(path, size):
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        model = ET.fromstring(archive.read('3D/3dmodel.model'))
    assert model.get('unit','millimeter') == 'millimeter'
    assert len(model.findall('.//{*}build/{*}item')) == 1
    vertices = [tuple(float(v.get(k)) for k in 'xyz') for v in model.iterfind('.//{*}vertex')]
    assert abs(min(v[2] for v in vertices)) < .001
    for coords, expected in zip(zip(*vertices), size):
        assert abs(max(coords)-min(coords)-expected) < .02, path
    edges = Counter()
    for tri in model.iterfind('.//{*}triangle'):
        a,b,c = (int(tri.get(key)) for key in ('v1','v2','v3'))
        assert len({a,b,c}) == 3 and 0 <= min(a,b,c) and max(a,b,c)<len(vertices)
        edges.update([(a,b),(b,c),(c,a)])
    assert edges and all(n==1 and edges[b,a]==1 for (a,b),n in edges.items()),path


def main():
    b,test,l,t = body(),body(True),lid(),slider()
    verify(b,test,l,t)
    OUT.mkdir(exist_ok=True)
    model = assembly(b,l,t)
    path = OUT/'assembly.step'
    assert export_step(model,path)
    readback = import_step(path)
    assert readback.is_valid and len(readback.solids()) == 3
    for part in (b,test,l,t):
        name=part.label
        if name in ('lid','slider'):
            part = Rot(X=180)*part
        box = part.bounding_box()
        part = Pos(-box.center().X,-box.center().Y,-box.min.Z)*part
        path = OUT/f'{name}.3mf'
        mesh = Mesher()
        mesh.add_shape(part, linear_deflection=.005, angular_deflection=.08, part_number=name)
        mesh.write(path)
        mesh_check(path,box.size)
        print(name,box.size,round(part.volume/1000,2),'cm³')


if __name__ == '__main__':
    main()
