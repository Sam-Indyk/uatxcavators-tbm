"""Read-only mesh export of the active Fusion design, for tools/import_fusion.py.

Run in Fusion (Scripts and Add-Ins, or the Fusion MCP with readOnly: true) with the master
assembly (SV-000 As-Ordered) active. It walks every occurrence, visible or not, skips the
'(envelope ...)' stand-in bodies, and writes all.bin + all.json to OUT. Takes a few seconds.
Then copy the two files to this machine and run:
    python3 tools/import_fusion.py <folder> "<source label>"
"""
import adsk.core, adsk.fusion, struct, json, os

OUT = 'C:/Users/lawre/Workspace/uatxcavators-tbm/uatxcavators-tbm/.fusion-sync/mesh-export'

def color(b):
    ap = b.appearance
    if ap is None: return None, ''
    for i in range(ap.appearanceProperties.count):
        pr = ap.appearanceProperties.item(i)
        if pr.objectType == adsk.core.ColorProperty.classType():
            c = adsk.core.ColorProperty.cast(pr).value
            if c: return [c.red, c.green, c.blue], ap.name
    return None, ap.name

def run(_context: str):
    d = adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct)
    os.makedirs(OUT, exist_ok=True)
    L = []
    def walk(occs, path):
        for o in occs:
            p = path + [o.component.name]
            for b in o.bRepBodies:
                if '(envelope' not in b.name: L.append((p, b))
            walk(o.childOccurrences, p)
    walk(d.rootComponent.occurrences, [])
    meta, off = [], 0
    with open(OUT + '/all.bin', 'wb') as fo:
        for i, (p, b) in enumerate(L):
            mc = b.meshManager.createMeshCalculator()
            mc.setQuality(adsk.fusion.TriangleMeshQualityOptions.LowQualityTriangleMesh)
            m = mc.calculate(); co = m.nodeCoordinatesAsDouble; ix = m.nodeIndices
            data = struct.pack('<II', len(co) // 3, len(ix)) + struct.pack('<%df' % len(co), *co) + struct.pack('<%dI' % len(ix), *ix)
            col, apn = color(b)
            try: mat = b.material.name
            except Exception: mat = ''
            try: kg = round(b.physicalProperties.mass, 3)
            except Exception: kg = 0
            meta.append(dict(i=i, path=p, n=b.name, vis=bool(b.isVisible), col=col, ap=apn, mat=mat, kg=kg, off=off, len=len(data)))
            fo.write(data); off += len(data)
    json.dump(meta, open(OUT + '/all.json', 'w'))
    print(len(L), 'bodies,', off, 'bytes')
