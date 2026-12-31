# Puts a brand's real artwork on objects and photographs them, with Blender (free, no add-ons).
# run: blender -b --factory-startup --python mockups.py -- <object> <out.png> --art <front.png> [--art2 <second.png>]
#          [--ground "#A9C9B0"] [--tint "#1D3FB8"] [--shape 4:3|1:1] [--width 1200] [--samples 40] [--groceries]
# object   bag     art: the logo, see-through background, about 9:4. --groceries fills it with bread, leeks and aubergines
#          tins    art: the whole label unrolled, 10:3, with the design repeated twice across, so each half faces front once
#          enamel  art: plate, see-through, square · art2: mug, see-through, square · tint: the rim colour
#          cards   art and art2: the two faces of a business card, 7:4, solid backgrounds
# Test at --width 480 --samples 10 first (seconds). A 1200px render on a laptop processor takes a minute or two, so run one at a time.
import argparse, bpy, math, os, sys
from mathutils import Vector
p = argparse.ArgumentParser(prog="mockups.py"); p.add_argument("object", choices=["bag", "tins", "enamel", "cards"]); p.add_argument("out")
p.add_argument("--art", required=True); p.add_argument("--art2"); p.add_argument("--ground", default="#E9E6DF"); p.add_argument("--tint", default="#1D3FB8")
p.add_argument("--shape", default="4:3"); p.add_argument("--width", type=int, default=1200); p.add_argument("--samples", type=int, default=40); p.add_argument("--groceries", action="store_true")
A = p.parse_args(sys.argv[sys.argv.index("--")+1:]); art = os.path.abspath(A.art); art2 = os.path.abspath(A.art2) if A.art2 else art
for f in (art, art2):
    if not os.path.exists(f): sys.exit(f"No artwork at {f}")
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

def col(h): return tuple(((x/12.92) if x <= .04045 else ((x+.055)/1.055)**2.4) for x in (int(h[i:i+2], 16)/255 for i in (1, 3, 5))) + (1,)
def mat(color=None, image=None, rough=.6, metal=0, coat=0, alpha=False, bump=0, scale=40):
    m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .08
    if color: b.inputs["Base Color"].default_value = col(color)
    if image:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(image); nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if alpha: nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 6
        u = nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .02
        nt.links.new(n.outputs["Fac"], u.inputs["Height"]); nt.links.new(u.outputs["Normal"], b.inputs["Normal"])
    return m
def mesh(name, verts, faces, m, uvs=None, smooth=True, sub=0):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m)
    if uvs:
        l = me.uv_layers.new(name="uv")
        for p in me.polygons:
            for li, vi in zip(p.loop_indices, p.vertices): l.data[li].uv = uvs[vi]
    if smooth: me.shade_smooth()
    if sub: s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = sub
    return o
def lathe(name, prof, m, seg=96, arc=(0, 2*math.pi), uv=True, sub=0):
    """Spins a profile of (radius, height). u runs round it, v up it."""
    full = abs(arc[1]-arc[0]-2*math.pi) < 1e-6; vs, uv_, fs = [], [], []; n = len(prof)
    for i in range(seg+1):
        a = arc[0] + (arc[1]-arc[0])*i/seg
        for j, (r, z) in enumerate(prof): vs.append((r*math.cos(a), r*math.sin(a), z)); uv_.append((i/seg, (z-prof[0][1])/((prof[-1][1]-prof[0][1]) or 1)))
    for i in range(seg):
        for j in range(n-1): fs.append((i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1))
    return mesh(name, vs, fs, m, uv_ if uv else None, sub=sub)
def group(objs, loc, rot=(0, 0, 0), k=1):
    e = bpy.data.objects.new("e", None); sc.collection.objects.link(e)
    for o in objs: o.parent = e
    e.location = loc; e.rotation_euler = [math.radians(r) for r in rot]; e.scale = (k, k, k); return e
def plane(w, h, m, loc, rot=(90, 0, 0)):
    o = mesh("p", [(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)], False)
    o.location = loc; o.rotation_euler = [math.radians(r) for r in rot]; return o
def bevel(o, w, s=3): b = o.modifiers.new("b", "BEVEL"); b.width = w; b.segments = s; b.limit_method = "ANGLE"; return o
def studio(ground):
    m = mat(ground, rough=.9); pts = [(-6, 0)] + [(2.6+1.6*math.sin(t), 1.6-1.6*math.cos(t)) for t in (i*math.pi/2/16 for i in range(17))] + [(4.2, 9)]
    vs = [(x, y, z) for y, z in pts for x in (-14, 14)]; mesh("cyc", vs, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(pts)-1)], m)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
    def area(loc, size, power, target=(0, 0, .8)):
        l = bpy.data.lights.new("l", "AREA"); l.energy = power; l.size = size; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    area((-3.6, -3.2, 4.6), 1.5, 330); area((4, -4, 2.6), 4, 70)
def camera(loc, target, lens=70):
    c = bpy.data.cameras.new("c"); c.lens = lens; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o

def aspect(f): i = bpy.data.images.load(f, check_existing=True); return i.size[0]/i.size[1]

def aubergine(loc, rot, k=1):
    prof = [(0, 0), (.12, .004), (.24, .05), (.31, .16), (.32, .30), (.28, .48), (.21, .68), (.165, .86), (.14, .98), (.08, 1.05), (0, 1.07)]
    body = lathe("aub", prof, mat("#3E1836", rough=.22, coat=.6), 48, uv=False, sub=2)
    cap = mat("#5E8C6A", rough=.6); vs, fs = [], []
    for i in range(50):
        a = i/50*2*math.pi; tip = .80 - .10*abs(math.cos(a*2.5)); vs += [(.05*math.cos(a), .05*math.sin(a), 1.10), (.155*math.cos(a), .155*math.sin(a), 1.00), ((.215-.05*(tip-.70)/.1)*math.cos(a)*1.02, (.215-.05*(tip-.70)/.1)*math.sin(a)*1.02, tip)]
    for i in range(50):
        j = (i+1) % 50; fs += [(3*i, 3*j, 3*j+1, 3*i+1), (3*i+1, 3*j+1, 3*j+2, 3*i+2)]
    c = mesh("cap", vs, fs, cap); s = c.modifiers.new("t", "SOLIDIFY"); s.thickness = .02
    stem = lathe("stem", [(.055, 1.07), (.045, 1.16), (.042, 1.26), (.05, 1.31), (0, 1.315)], cap, 24, uv=False, sub=1)
    return group([body, c, stem], loc, rot, k)

if A.object == "bag":
    studio(A.ground); kraft = mat("#CFA877", rough=.85, bump=.18, scale=9)
    W, D, H = 1.5, .8, 2.05; vs, fs, nz = [], [], 14          # an open paper bag, slightly crumpled, with a pinked top edge
    ring = [(-W/2+W*i/24, -D/2) for i in range(24)] + [(W/2, -D/2+D*i/12) for i in range(12)] + [(W/2-W*i/24, D/2) for i in range(24)] + [(-W/2, D/2-D*i/12) for i in range(12)]; R = len(ring)
    for j in range(nz+1):
        t = j/nz
        for i, (x, y) in enumerate(ring):
            side = 24 <= i < 36 or 60 <= i < 72; pinch = .13*t*(1-abs(y)/(D/2)) if side else 0; w = .016*t*math.sin(x*4+t*5)*math.sin(t*3)
            vs.append((x*(1+.02*t) - math.copysign(pinch, x) , y*(1+.05*t) + (w if not side else 0), H*t + (.035 if j == nz and i % 2 else 0)))
    for j in range(nz):
        for i in range(R): k = (i+1) % R; fs.append((j*R+i, j*R+k, (j+1)*R+k, (j+1)*R+i))
    fs.append(tuple(range(R-1, -1, -1))); bag = mesh("bag", vs, fs, kraft, smooth=False); s = bag.modifiers.new("t", "SOLIDIFY"); s.thickness = .014
    logo = plane(1.28, 1.28/aspect(art), mat(image=art, rough=.8, alpha=True), (0, -D/2-.036, 1.12), (90.55, 0, 0)); logo.visible_shadow = False
    if A.groceries:
        def leek(x, y, r):
            a = lathe("l", [(.075, 0), (.075, 1.0)], mat("#EEF3E4", rough=.5), 24, uv=False); fl = []
            for q in range(5):
                an = q*1.25; g = mat(["#5E8C6A", "#3A6647", "#7FA886"][q % 3], rough=.55)
                pts = [(.05+.03*t*t*4, .95+t*.8) for t in (i/8 for i in range(9))]; v = []
                for i, (rr, z) in enumerate(pts):
                    wd = .085*(1-(i/8)**2)+.008; v += [(rr*math.cos(an)-wd*math.sin(an), rr*math.sin(an)+wd*math.cos(an), z), (rr*math.cos(an)*1.35, rr*math.sin(an)*1.35, z-.02), (rr*math.cos(an)+wd*math.sin(an), rr*math.sin(an)-wd*math.cos(an), z)]
                fl.append(mesh("lf", v, [(3*i+c, 3*i+c+1, 3*i+c+4, 3*i+c+3) for i in range(8) for c in (0, 1)], g))
            return group([a]+fl, (x, y, .95), r)
        leek(.30, .08, (3, 5, 0)); leek(.47, -.06, (0, 9, 40))
        bread = mesh("b", *(lambda n: ([(0.17*math.cos(a)*s, .17*math.sin(a)*s, z) for z, s in ((0, .9), (.5, 1), (1.0, 1), (1.35, .92), (1.55, .62), (1.62, .2)) for a in (i/n*2*math.pi for i in range(n))], [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(5) for i in range(n)]))(24), mat("#C98645", rough=.75, bump=.5, scale=7), sub=2); bread.location = (-.38, .05, .92); bread.rotation_euler = (0, math.radians(-13), 0)
        aubergine((-.02, .06, 1.38), (4, 6, 30), .95)
        aubergine((1.16, -.62, .27), (90, 0, 48), .9)
    camera((.75, -7.9, 2.3), (.34, 0, 1.2) if A.groceries else (.02, 0, 1.05), 70)
elif A.object == "tins":
    studio(A.ground); steel = mat("#D9D6D0", rough=.24, metal=1); dark = mat("#5A5650", rough=.35, metal=1); label = mat(image=art, rough=.42, coat=.35)
    r, h = .52, 1.36
    def tin(loc, turn, opened=False, rot=(0, 0)):
        prof = [(r-.06, .035), (r-.03, 0), (r+.012, 0), (r+.018, .02), (r+.012, .045), (r-.008, .06), (r-.008, h-.06), (r+.012, h-.045), (r+.018, h-.02), (r+.012, h), (r-.03, h), (r-.035, h-.05)]
        ob = [lathe("body", prof, steel, uv=False), lathe("lab", [(r+.002, .085), (r+.002, h-.085)], label, 128), lathe("base", [(0, .035), (r-.06, .035)], steel, uv=False)]
        if opened:
            ob += [lathe("in", [(r-.035, h-.05), (r-.04, .06), (0, .06)], dark, uv=False)]
            lid = [lathe("lid", [(0, .012), (r-.16, .012), (r-.14, .0), (r-.10, .0), (r-.085, .014), (r-.05, .014)], steel, uv=False)]
            pull = bpy.data.curves.new("c", "CURVE"); pull.dimensions = "3D"; pull.bevel_depth = .018; sp = pull.splines.new("BEZIER"); sp.bezier_points.add(3); sp.use_cyclic_u = True
            for p, (x, y) in zip(sp.bezier_points, ((-.16, 0), (0, .085), (.16, 0), (0, -.085))): p.co = (x, y, .035); p.handle_left_type = p.handle_right_type = "AUTO"
            po = bpy.data.objects.new("p", pull); sc.collection.objects.link(po); pull.materials.append(steel); po.location = (-.12, 0, 0); lid.append(po)
            g = group(lid, (.0, r-.05+.13, h+.44), (70, 0, 0)); ob.append(g)
        else: ob += [lathe("top", [(0, h-.05), (r-.16, h-.05), (r-.14, h-.065), (r-.10, h-.065), (r-.085, h-.05), (r-.035, h-.05)], steel, uv=False)]
        return group(ob, loc, (rot[0], rot[1], turn))
    # u starts at +x and runs anticlockwise; the first half of the label is centred at u = .25, so turn that to face the camera at -y
    front = -90 - .25*360
    tin((-.98, .1, 0), front+22); tin((.12, -.12, 0), front+4, True); tin((1.24, .12, 0), front-52)
    camera((.35, -7.6, 2.5), (.13, .1, .93), 68)
elif A.object == "enamel":
    studio(A.ground); en = mat("#FBFAF5", rough=.16, coat=1); blue = mat(A.tint, rough=.2, coat=1)
    def plate(loc, rot, k=1):
        ob = [lathe("pl", [(0, .03), (.62, .03), (.72, .045), (.80, .12), (.86, .16), (1.06, .19), (1.10, .2)], en, 128, uv=False), lathe("un", [(0, 0), (.62, 0), (.74, .015), (.82, .09), (.88, .13), (1.10, .175)], en, 128, uv=False), lathe("rim", [(1.085, .2), (1.10, .214), (1.125, .21), (1.13, .19), (1.115, .172), (1.09, .172)], blue, 128, uv=False)]
        ob.append(plane(1.06, 1.06/aspect(art), mat(image=art, rough=.2, coat=1, alpha=True), (0, 0, .0335), (0, 0, 0)))
        return group(ob, loc, rot, k)
    plate((-.62, 1.05, 1.13), (78, 0, 10), 1.0)
    def mug(loc, turn, img, k=1):
        R, H = .44, .86; ob = [lathe("m", [(0, 0), (R-.05, 0), (R-.01, .02), (R, .06), (R, H), (R+.012, H+.012)], en, 96, uv=False), lathe("mi", [(0, .04), (R-.05, .04), (R-.03, .08), (R-.02, H)], en, 96, uv=False), lathe("mr", [(R-.022, H), (R-.012, H+.022), (R+.012, H+.026), (R+.026, H+.01), (R+.014, H-.008)], blue, 96, uv=False)]
        ob.append(lathe("art", [(R+.0025, .13), (R+.0025, .74)], mat(image=img, rough=.18, coat=1, alpha=True), 48, (0, .61/R/1.0*aspect(img))))
        c = bpy.data.curves.new("h", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .045; s = c.splines.new("BEZIER"); s.bezier_points.add(3)
        for p, (x, z) in zip(s.bezier_points, ((R-.02, .70), (R+.27, .66), (R+.25, .30), (R-.02, .19))): p.co = (x, 0, z); p.handle_left_type = p.handle_right_type = "AUTO"
        o = bpy.data.objects.new("h", c); sc.collection.objects.link(o); c.materials.append(blue); o.rotation_euler = (0, 0, math.radians(125)); ob.append(o)
        return group(ob, loc, (0, 0, turn), k)
    mug((.98, -.30, 0), -90-40, art2, 1.12)
    camera((.35, -7.4, 2.7), (.12, .1, 1.0), 69)

else:
    studio(A.ground); edge = mat("#F7F5F0", rough=.8); cw, ch, th = 1.75, 1.0, .022
    def card(img, loc, rot):
        b = mesh("c", [(x*cw/2, y*ch/2, z) for z in (0, th) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], edge, smooth=False)
        return group([b, plane(cw, ch, mat(image=img, rough=.55), (0, 0, th+.0006), (0, 0, 0))], loc, rot)
    for i in range(14): card(art, (-.62 + .004*math.sin(i*2.1), .35 + .004*math.cos(i*1.7), i*(th+.001)), (0, 0, 14 + 1.2*math.sin(i*1.3)))
    for i in range(3): card(art2, (.98 + .006*i, -.30 - .004*i, i*(th+.001)), (0, 0, -11 + 1.5*i))
    camera((.3, -5.2, 5.4), (.2, .02, 0), 66)

sc.render.engine = "CYCLES"; sc.cycles.samples = A.samples; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 8
w, h = map(float, A.shape.split(":")); sc.render.resolution_x = A.width; sc.render.resolution_y = round(A.width*h/w)
sc.view_settings.view_transform = "Standard"      # AgX, the default, greys brand colours
sc.render.image_settings.file_format = "PNG"; sc.render.filepath = os.path.abspath(A.out); bpy.ops.render.render(write_still=True)
