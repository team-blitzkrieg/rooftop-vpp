"""Fusion script: build the Tier 1 Edge Unit assembly from the GrabCAD STEP files.

Run in Fusion: Utilities > Scripts and Add-Ins > + (Script from my computer) > pick this folder > Run.
It makes a new design, imports the box, Pi 4, RS485 converter, RTC and two PG7 glands, finds the
inside of the box with ray casts, lays the boards out on a 3 mm base plate (6 mm stand-off gap),
puts the glands in the bottom wall, checks interference and lid clearance, then writes:
  ../../results/assembly_report.json, ../../results/edge-unit-tier1.png, ../../results/edge-unit-tier1.step
Layout is a first pass: refine with joints in Fusion afterwards.
"""
import adsk.core, adsk.fusion, traceback, os, math, json

HERE = os.path.dirname(os.path.realpath(__file__))
CAD = os.path.abspath(os.path.join(HERE, '..', '..'))
STEP = os.path.join(CAD, 'parts', 'step')
OUT = os.path.join(CAD, 'results')

BOX = '04-ip65-box__Junction Box Assembly.STEP'
BOARDS = [  # name, file   (placed in this order)
    ('Raspberry Pi 4', '01-raspberry-pi-4b__Raspberry Pi 4 Model B.STEP'),
    ('RS485 isolated', '02-usb-rs485-isolated__Converter_USB_TO_RS232-485_TTL_no_clamp.STEP'),
    ('DS3231 RTC', '03-ds3231-rtc__DS3231 RTC.step'),
]
GLAND = '05-pg7-gland__PG7 Cable Gland.stp'

MARGIN, GAP, PLATE, STANDOFF = 0.5, 0.8, 0.3, 0.6   # cm (Fusion's internal unit)

app = adsk.core.Application.get()
ui = app.userInterface
log = {'notes': []}


def P(x, y, z): return adsk.core.Point3D.create(x, y, z)
def V(x, y, z): return adsk.core.Vector3D.create(x, y, z)
def mm(v): return round(v * 10, 1)


def bb(occ):
    b = occ.boundingBox
    return b.minPoint, b.maxPoint


def size(occ):
    a, b = bb(occ)
    return [b.x - a.x, b.y - a.y, b.z - a.z]


def center(occ):
    a, b = bb(occ)
    return P((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2)


def rotate(occ, axis, deg):
    r = adsk.core.Matrix3D.create()
    r.setToRotation(math.radians(deg), axis, center(occ))
    m = occ.transform2
    m.transformBy(r)
    occ.transform2 = m


def move_min_to(occ, x, y, z):
    a, _ = bb(occ)
    m = occ.transform2
    t = m.translation
    t.add(V(x - a.x, y - a.y, z - a.z))
    m.translation = t
    occ.transform2 = m


def thin_to_z(occ):
    """Turn the part so its thinnest side is vertical (boards lie flat)."""
    s = size(occ)
    i = s.index(min(s))
    if i == 0: rotate(occ, V(0, 1, 0), 90)
    elif i == 1: rotate(occ, V(1, 0, 0), 90)


def long_to(occ, axis):
    s = size(occ)
    if axis == 'x' and s[1] > s[0]: rotate(occ, V(0, 0, 1), 90)
    if axis == 'y' and s[0] > s[1]: rotate(occ, V(0, 0, 1), 90)


def import_step(root, fname, name):
    im = app.importManager
    opts = im.createSTEPImportOptions(os.path.join(STEP, fname))
    before = root.occurrences.count
    try:
        res = im.importToTarget2(opts, root)
        occ = res.item(0) if res and res.count else None
    except Exception:
        im.importToTarget(opts, root)
        occ = None
    if occ is None:
        occ = root.occurrences.item(root.occurrences.count - 1)
    if root.occurrences.count == before:
        raise RuntimeError('import failed: ' + fname)
    try:
        occ.component.name = name
    except Exception:
        pass
    return occ


def ray_hits(root, origin, direction):
    pts = adsk.core.ObjectCollection.create()
    root.findBRepUsingRay(origin, direction, adsk.fusion.BRepEntityTypes.BRepFaceEntityType, -1.0, True, pts)
    return [pts.item(i) for i in range(pts.count)]


def nearest(origin, hits):
    return min(hits, key=lambda p: origin.distanceTo(p)) if hits else None


def walk(occ):
    yield occ
    for i in range(occ.childOccurrences.count):
        yield from walk(occ.childOccurrences.item(i))


def run(context):
    try:
        os.makedirs(OUT, exist_ok=True)
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.DirectDesignType
        root = design.rootComponent

        # 1. Box: import, hide lid and latches, lay flat, open side up
        box = import_step(root, BOX, 'IP65 box')
        lid_parts = [o for o in walk(box) if o != box and any(k in o.name.lower() for k in ('couvercle', 'loquet', 'lid'))]
        for o in lid_parts:
            o.isLightBulbOn = False
        thin_to_z(box)
        a, b = bb(box)
        c = center(box)
        top = P(c.x, c.y, b.z + 5)
        hit = nearest(top, ray_hits(root, top, V(0, 0, -1)))
        if hit is None or hit.z > (a.z + b.z) / 2:
            rotate(box, V(1, 0, 0), 180)
            log['notes'].append('box turned over so the open side faces up')
        move_min_to(box, 0, 0, 0)
        a, b = bb(box)
        c = center(box)
        top = P(c.x, c.y, b.z + 5)
        floor = nearest(top, ray_hits(root, top, V(0, 0, -1))).z
        mid = P(c.x, c.y, floor + 1.0)
        walls = {}
        for k, d in {'x0': V(-1, 0, 0), 'x1': V(1, 0, 0), 'y0': V(0, -1, 0), 'y1': V(0, 1, 0)}.items():
            h = nearest(mid, ray_hits(root, mid, d))
            walls[k] = (h.x if k[0] == 'x' else h.y) if h else None
        x0, x1, y0, y1 = walls['x0'], walls['x1'], walls['y0'], walls['y1']
        log['box_outer_mm'] = [mm(v) for v in size(box)]
        log['box_inner_mm'] = {'x': mm(x1 - x0), 'y': mm(y1 - y0), 'floor_z': mm(floor), 'rim_z': mm(b.z)}

        # 2. Base plate (3 mm) on the floor
        plate_c = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        plate_c.component.name = 'Base plate 3 mm'
        px0, py0, px1, py1 = x0 + MARGIN / 2, y0 + MARGIN / 2, x1 - MARGIN / 2, y1 - MARGIN / 2
        obb = adsk.core.OrientedBoundingBox3D.create(
            P((px0 + px1) / 2, (py0 + py1) / 2, floor + PLATE / 2), V(1, 0, 0), V(0, 1, 0),
            px1 - px0, py1 - py0, PLATE)
        body = adsk.fusion.TemporaryBRepManager.get().createBox(obb)
        plate_c.component.bRepBodies.add(body)
        zb = floor + PLATE + STANDOFF

        # 3. Boards: lie flat, long side along X, shelf-pack from the corner
        placed, cx, cy, row = {}, x0 + MARGIN, y0 + MARGIN, 0.0
        for name, f in BOARDS:
            o = import_step(root, f, name)
            thin_to_z(o)
            long_to(o, 'x')
            w, d, h = size(o)
            if cx + w > x1 - MARGIN:
                cx, cy, row = x0 + MARGIN, cy + row + GAP, 0.0
            move_min_to(o, cx, cy, zb)
            fits = (cy + d <= y1 - MARGIN) and (cx + w <= x1 - MARGIN)
            placed[name] = {'size_mm': [mm(w), mm(d), mm(h)], 'at_mm': [mm(cx), mm(cy), mm(zb)], 'fits_in_box': fits}
            cx, row = cx + w + GAP, max(row, d)
            placed[name]['occ'] = o
        log['boards'] = {k: {kk: vv for kk, vv in v.items() if kk != 'occ'} for k, v in placed.items()}

        # 4. Two PG7 glands through the bottom (y0) wall, long axis along Y
        glands = []
        for i, fx in enumerate((1 / 3, 2 / 3)):
            g = import_step(root, GLAND, 'PG7 gland %d' % (i + 1))
            s = size(g)
            ax = s.index(max(s))
            if ax == 0: rotate(g, V(0, 0, 1), 90)
            elif ax == 2: rotate(g, V(1, 0, 0), 90)
            w, d, h = size(g)
            gx = x0 + (x1 - x0) * fx - w / 2
            gy = (a.y + y0) / 2 - d / 2
            move_min_to(g, gx, gy, floor + 1.2)
            glands.append(g)
        log['notes'].append('glands sit in the wall with no hole cut: their clash with the box is expected')

        # 5. Lid clearance above the tallest board
        for o in lid_parts:
            o.isLightBulbOn = True
        clear = {}
        for name, v in placed.items():
            o = v['occ']
            oc = center(o)
            _, ob = bb(o)
            start = P(oc.x, oc.y, ob.z + 0.01)
            o.isLightBulbOn = False
            h = nearest(start, ray_hits(root, start, V(0, 0, 1)))
            o.isLightBulbOn = True
            clear[name] = mm(h.z - ob.z) if h else None
        log['air_above_board_mm'] = clear

        # 6. Interference between all parts
        coll = adsk.core.ObjectCollection.create()
        for o in [box] + [v['occ'] for v in placed.values()] + glands:
            coll.add(o)
        clashes = []
        try:
            res = design.analyzeInterference(design.createInterferenceInput(coll))
            for r in res:
                n1 = r.entityOne.assemblyContext.name if r.entityOne.assemblyContext else r.entityOne.name
                n2 = r.entityTwo.assemblyContext.name if r.entityTwo.assemblyContext else r.entityTwo.name
                clashes.append({'a': n1, 'b': n2, 'volume_mm3': round(r.interferenceBody.volume * 1000, 1)})
        except Exception as e:
            log['notes'].append('interference check failed: %s' % e)
        log['interference'] = clashes

        # 7. Outputs: render with lid hidden, STEP export, save to the active project
        for o in lid_parts:
            o.isLightBulbOn = False
        vp = app.activeViewport
        cam = vp.camera
        cam.viewOrientation = adsk.core.ViewOrientations.IsoTopRightViewOrientation
        cam.isFitView = True
        vp.camera = cam
        vp.refresh()
        vp.saveAsImageFile(os.path.join(OUT, 'edge-unit-tier1.png'), 1600, 1000)
        for o in lid_parts:
            o.isLightBulbOn = True
        em = design.exportManager
        em.execute(em.createSTEPExportOptions(os.path.join(OUT, 'edge-unit-tier1.step'), root))
        for o in lid_parts:
            o.isLightBulbOn = False
        try:
            doc.saveAs('Edge-Unit-Tier1', app.data.activeProject.rootFolder, 'Edge Unit Tier 1 first-pass assembly', '')
            log['saved_to'] = 'Fusion project: ' + app.data.activeProject.name
        except Exception as e:
            log['notes'].append('not saved to cloud: %s' % e)

        with open(os.path.join(OUT, 'assembly_report.json'), 'w', encoding='utf-8') as fh:
            json.dump(log, fh, indent=1)
        ui.messageBox('Edge Unit assembly done.\nReport: ' + os.path.join(OUT, 'assembly_report.json'))
    except Exception:
        msg = traceback.format_exc()
        try:
            os.makedirs(OUT, exist_ok=True)
            with open(os.path.join(OUT, 'assembly_error.txt'), 'w', encoding='utf-8') as fh:
                fh.write(msg)
        except Exception:
            pass
        ui.messageBox('Edge Unit assembly failed:\n' + msg)
