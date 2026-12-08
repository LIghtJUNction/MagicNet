"""Native 3D concept cinematography for MagicNet; Blender 4.3+.

blender -b -t 8 --python scenes.py -- --shot fiber --time 1.2 --width 1280 --out frame.png
blender -b -t 8 --python scenes.py -- --shot fiber --range 0:72 --width 1920 --out frames/fiber

Frame ranges are half-open, local to a shot, at --fps (24 by default).
The objects are conceptual visual metaphors, not depictions of MagicNet hardware.
"""
import argparse
import math
import os
from pathlib import Path
import random
import sys
import time

import bpy
from mathutils import Vector

TAU = 2 * math.pi


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def mix(a, b, p):
    return a + (b - a) * p


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def material(name, color, metal=0.0, rough=0.4, emission=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    if 'Coat Weight' in p.inputs:
        p.inputs['Coat Weight'].default_value = .25
        p.inputs['Coat Roughness'].default_value = .2
    if emission:
        p.inputs['Emission Color'].default_value = (*emission, 1)
        p.inputs['Emission Strength'].default_value = strength
    return m


def curve(name, pts, radius, mat, resolution=4, caps=True):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions = '3D'
    c.resolution_u = 1
    c.bevel_depth = radius
    c.bevel_resolution = resolution
    c.use_fill_caps = caps
    s = c.splines.new('POLY')
    s.points.add(len(pts) - 1)
    for p, xyz in zip(s.points, pts):
        p.co = (*xyz, 1)
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


def set_curve(o, pts):
    for p, xyz in zip(o.data.splines[0].points, pts):
        p.co = (*xyz, 1)


def box(name, loc, scale, mat, bevel=.04):
    x, y, z = [s / 2 for s in scale]
    verts = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.data.materials.append(mat)
    if bevel:
        mod = o.modifiers.new('Fine machined edge', 'BEVEL')
        mod.width = bevel
        mod.segments = 3
        mod = o.modifiers.new('Surface normals', 'WEIGHTED_NORMAL')
        mod.keep_sharp = True
    return o


def sphere(name, loc, radius, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=radius, location=loc)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    for f in o.data.polygons:
        f.use_smooth = True
    return o


def cylinder(name, loc, radius, depth, mat, axis='Z', vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o = bpy.context.object
    o.name = name
    if axis == 'Y':
        o.rotation_euler.x = math.pi / 2
    elif axis == 'X':
        o.rotation_euler.y = math.pi / 2
    o.data.materials.append(mat)
    for f in o.data.polygons:
        f.use_smooth = True
    return o


def area(name, loc, target, color, power, size, size_y=None):
    light = bpy.data.lights.new(name, 'AREA')
    light.energy = power
    light.color = color
    if size_y:
        light.shape = 'RECTANGLE'
        light.size = size
        light.size_y = size_y
    else:
        light.shape = 'DISK'
        light.size = size
    o = bpy.data.objects.new(name, light)
    bpy.context.collection.objects.link(o)
    o.location = loc
    point_at(o, target)
    return o


def point_at(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()


def camera(loc, target, lens=50, fstop=3.5, focus=None):
    c = bpy.data.cameras.new('Cinema camera')
    o = bpy.data.objects.new('Cinema camera', c)
    bpy.context.collection.objects.link(o)
    o.location = loc
    point_at(o, target)
    c.lens = lens
    c.sensor_width = 36
    c.clip_start = .03
    c.clip_end = 300
    c.dof.use_dof = fstop > 0
    c.dof.aperture_fstop = max(.5, fstop)
    c.dof.aperture_blades = 7
    c.dof.focus_distance = (Vector(focus or target) - o.location).length
    bpy.context.scene.camera = o
    return o


def orient_camera(c, loc, target, focus=None):
    c.location = loc
    point_at(c, target)
    c.data.dof.focus_distance = (Vector(focus or target) - c.location).length


def base_scene(engine, width, samples, threads):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    sc = bpy.context.scene
    # Blender 5 restored the shorter EEVEE engine identifier.
    try:
        sc.render.engine = engine
    except TypeError:
        if engine != 'BLENDER_EEVEE_NEXT':
            raise
        sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = width
    sc.render.resolution_y = round(width * 9 / 16)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.color_depth = '8'
    sc.render.film_transparent = False
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = threads
    sc.world.use_nodes = True
    world = sc.world.node_tree.nodes.get('Background')
    world.inputs['Color'].default_value = (.035, .045, .065, 1)
    world.inputs['Strength'].default_value = .16
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except TypeError:
        pass
    sc.view_settings.exposure = .25
    if engine == 'CYCLES':
        sc.cycles.samples = samples
        sc.cycles.use_denoising = False
        sc.cycles.max_bounces = 4
        sc.cycles.diffuse_bounces = 2
        sc.cycles.glossy_bounces = 3
        sc.cycles.transparent_max_bounces = 2
        sc.render.use_persistent_data = True
    else:
        sc.eevee.taa_render_samples = samples
        sc.eevee.use_raytracing = False
    # Legacy scene compositor on Blender 4; Blender 5 finishing is external.
    if hasattr(sc, 'node_tree'):
        # Very restrained optical glare; the geometry and area reflections carry the image.
        sc.use_nodes = True
        nodes = sc.node_tree.nodes
        nodes.clear()
        render = nodes.new('CompositorNodeRLayers')
        glare = nodes.new('CompositorNodeGlare')
        glare.glare_type = 'FOG_GLOW'
        glare.quality = 'MEDIUM'
        glare.threshold = 1.8
        glare.size = 7
        glare.mix = -.88
        composite = nodes.new('CompositorNodeComposite')
        sc.node_tree.links.new(render.outputs['Image'], glare.inputs['Image'])
        sc.node_tree.links.new(glare.outputs['Image'], composite.inputs['Image'])
    mats = {
        'steel': material('Brushed silver quartz', (.36,.42,.48), .88, .23),
        'bright': material('Polished edge', (.62,.68,.72), .93, .14),
        'ceramic': material('Graphite ceramic', (.022,.027,.036), .22, .29),
        'black': material('Soft black', (.004,.006,.010), .05, .64),
        'blue': material('Cold blue signal', (.055,.24,.52), .55, .22, (.07,.34,.95), 3.8),
        'orange': material('Amber signal', (.52,.15,.027), .4, .22, (1.0,.22,.035), 3.4),
        'white': material('White signal', (.55,.65,.74), .6, .2, (.65,.8,1.0), 2.3),
        'blue_dim': material('Blue route', (.04,.16,.29), .7, .26, (.03,.12,.28), .55),
        'orange_dim': material('Amber route', (.23,.07,.016), .7, .25, (.3,.065,.012), .45),
    }
    return mats


def studio_lights(target=(0,0,0), scale=1):
    area('Long silver reflection', (-4*scale,-2*scale,7*scale), target, (.76,.86,1), 950*scale, 7*scale, .75*scale)
    area('Warm edge', (5*scale,2*scale,3*scale), target, (1,.56,.28), 480*scale, 5*scale, .3*scale)
    area('Soft top', (0,4*scale,8*scale), target, (.7,.81,1), 750*scale, 5*scale)
    area('Front separator', (-2*scale,-6*scale,2*scale), target, (.65,.78,1), 150*scale, 4*scale, 1*scale)


def hex_points(rings, gap):
    return [(gap*(q+r*.5), gap*math.sqrt(3)/2*r, q, r)
            for q in range(-rings,rings+1) for r in range(-rings,rings+1)
            if max(abs(q),abs(r),abs(q+r)) <= rings]


def fiber_scene(m):
    # One continuous physical bundle. Coherent bending is more legible than independent noise.
    coords = hex_points(4, .155)
    paths = []
    for i,(ox,oz,q,r) in enumerate(coords):
        def path(u, ox=ox, oz=oz):
            y = -7 + u*14
            twist = .16*math.sin((u-.5)*math.pi)
            return (ox*math.cos(twist)-oz*math.sin(twist)+.85*math.sin((u-.5)*math.pi),
                    y, ox*math.sin(twist)+oz*math.cos(twist)+.42*math.cos(u*math.pi))
        paths.append(path)
        curve('Continuous silver fiber %02d'%i,[path(j/100) for j in range(101)],.060,m['steel'],3)
    pulses=[]
    visible=[i for i,(_,_,q,r) in enumerate(coords) if q==4 or q+r==4]
    for i,idx in enumerate(visible):
        p=paths[idx]
        color=m['orange'] if i in (2,6) else m['blue']
        obj=curve('Travelling signal %02d'%i,[p(j/40*.08) for j in range(41)],.063,color,3)
        pulses.append((obj,p,i))
    box('Infinite graphite floor',(0,0,-1.1),(100,100,.1),m['black'],0)
    studio_lights(scale=1.15)
    c=camera((4.8,-6.2,2.8),(0,-1.1,0),65,2.1)
    def update(t):
        q=clamp(t/3)
        orient_camera(c,(mix(4.9,3.8,q),mix(-6.8,-4.1,q),mix(2.5,2.85,q)),(.08,mix(-1.4,.5,q),.04))
        for obj,p,i in pulses:
            u=(.08+i*.107+t*.23)%1
            set_curve(obj,[p(clamp(u+j/40*.052)) for j in range(41)])
    return update


def fiber_end_scene(m):
    pts=hex_points(5,.235)
    for i,(x,z,q,r) in enumerate(pts):
        y=(math.sin(i*.75)*.025)
        cylinder('Ferrule %03d'%i,(x,y+.75,z),.108,1.6,m['steel'],'Y')
        cylinder('Dark aperture %03d'%i,(x,y-.056,z),.085,.012,m['black'],'Y')
        color=m['blue'] if (q-r)%6==0 else m['orange'] if (q+r)%9==0 else m['white']
        cylinder('Optical core %03d'%i,(x,y-.064,z),.054,.013,color,'Y')
        # A chrome ring around the flat luminous face gives true macro surface structure.
        ringpts=[(x+.087*math.cos(a*TAU/40),y-.07,z+.087*math.sin(a*TAU/40)) for a in range(41)]
        curve('Rim %03d'%i,ringpts,.012,m['bright'],2)
    studio_lights(target=(0,0,0),scale=.75)
    c=camera((1.7,-4.6,1.3),(.05,0,0),80,3.2)
    def update(t):
        q=clamp(t/1.5)
        orient_camera(c,(mix(1.9,1.55,q),mix(-4.8,-3.8,q),mix(1.2,.95,q)),(.03,0,0))
    return update


def terrain_path(u,k=0):
    y=-7+14*u
    x=2.2*math.sin((u-.1)*math.pi*1.2)+k*.23-1.15
    return (x,y,.14)


def terrain_scene(m):
    random.seed(29)
    box('Monolithic substrate',(0,0,-.5),(15,18,.9),m['black'],.12)
    # Porcelain topography, with a deliberately carved corridor carrying the shared path.
    for i in range(-8,9):
        for j in range(-9,10):
            x=i*.74
            y=j*.74
            u=(y+7)/14
            px=terrain_path(u)[0]
            if abs(x-px)<.8:
                continue
            h=.12+.72*(.5+.5*math.sin(i*.45+j*.23))**2+random.random()*.18
            o=box('Ceramic topography %d %d'%(i,j),(x,y,h/2-.03),(.65,.65,h),m['ceramic'],.035)
    for k in range(-2,3):
        curve('Sculpted conductor %d'%k,[terrain_path(j/130,k) for j in range(131)],.045,m['bright'],3)
    pulses=[]
    for k in (-2,0,2):
        p=lambda u,k=k:terrain_path(u,k)
        obj=curve('Terrain signal %d'%k,[p(j/40*.05) for j in range(41)],.051,m['orange'] if k==0 else m['blue'],3)
        pulses.append((obj,p,k))
    # Two lateral routes suggest a world beyond the central corridor.
    for y,d in [(-2.3,-1),(3.2,1)]:
        px=terrain_path((y+7)/14)[0]
        pts=[(px+d*u*4,y+1.2*math.sin(u*math.pi/2),.11) for u in [j/65 for j in range(66)]]
        curve('Side channel',pts,.025,m['steel'],2)
    area('Long topography wash',(-3,-5,8),(0,0,0),(.65,.78,1),1500,9,3)
    area('Low raking edge',(6,2,3),(0,0,0),(1,.48,.2),900,8,.5)
    area('Silver stripe',(-6,6,5),(0,0,0),(.6,.78,1),1400,7,1)
    c=camera((7,-7,10),(0,0,0),50,5)
    def update(t):
        q=clamp(t/2)
        orient_camera(c,(mix(7.2,5.8,q),mix(-7.2,-4.6,q),mix(10.5,8.6,q)),(mix(0,.3,q),mix(0,1.3,q),.1))
        for obj,p,k in pulses:
            u=(.12+k*.11+t*.27)%1
            set_curve(obj,[p(clamp(u+j/40*.09)) for j in range(41)])
    return update


def slice_scene(m):
    # A literal cut section: suspended thin ceramic strata with exposed metal conductors.
    pulses=[]
    for layer in range(5):
        z=(layer-2)*.52
        plate=box('Cut ceramic stratum %d'%layer,(0,0,z),(8.5,3.2,.20),m['ceramic'],.025)
        for lane in range(4):
            yy=-1.1+lane*.72
            pts=[]
            for j in range(81):
                u=j/80
                xx=mix(-4.3,4.3,u)
                y=yy+.26*math.sin(u*TAU+layer*.9+lane*.2)
                pts.append((xx,y,z+.115))
            color=m['blue_dim'] if (layer+lane)%3 else m['orange_dim']
            curve('Exposed path %d %d'%(layer,lane),pts,.028,color,3)
            if layer==4 and lane in (0,2):
                def path(u,z=z,yy=yy,layer=layer,lane=lane):
                    return (mix(-4.3,4.3,u), yy+.26*math.sin(u*TAU+layer*.9+lane*.2), z+.115)
                pulse=curve('Section trace %d'%lane,[path(j/30*.06) for j in range(31)],.031,m['orange'] if lane==2 else m['blue'],3)
                pulses.append((pulse,path,lane))
    area('Section rim',(-2,-5,6),(0,0,0),(.7,.85,1),1100,8,2)
    area('Slice amber',(4,3,2),(0,0,0),(1,.43,.15),650,6,.5)
    c=camera((6,-10,6),(0,0,0),62,5)
    def update(t):
        q=clamp(t/1.5)
        orient_camera(c,(mix(5.8,4.9,q),mix(-10,-8.8,q),mix(6.0,5.0,q)),(0,0,0))
        for obj,path,lane in pulses:
            u=(.12+t*.38+lane*.18)%1
            set_curve(obj,[path(clamp(u+j/30*.07)) for j in range(31)])
    return update


def split_path(u, branch, offset=0):
    # A shared tangent before the fork makes connection and separation visually causal.
    y=-6.2+12.4*u
    q=smooth((u-.43)/.52)
    x=branch*(.75*(1-q)+3.45*q)+offset*(1+.38*q)
    z=.32+.16*math.sin(u*math.pi)
    return (x,y,z)


def splitter_scene(m):
    box('Black stage',(0,0,-.64),(100,100,.15),m['black'],0)
    # Broad, shallow ceramic guide; no labels or ports falsely implying a shipping device.
    body=box('Sculptural routing guide',(0,.1,-.05),(3.0,2.2,.62),m['ceramic'],.25)
    edge=box('Titanium lower seam',(0,.1,-.31),(3.02,2.22,.065),m['bright'],.19)
    for branch in (-1,0,1):
        for lane in range(-3,4):
            off=lane*.115+branch*.035
            # Keep one incoming bundle, three separate outgoing ribbon bundles.
            p=lambda u,branch=branch,off=off:split_path(u,branch,off)
            curve('Routed silver strand %d %d'%(branch,lane),[p(j/140) for j in range(141)],.040,m['steel'],3)
        color=m['blue_dim'] if branch==-1 else m['orange_dim'] if branch==1 else m['bright']
        p=lambda u,branch=branch:split_path(u,branch,.0)
        curve('Visible route %d'%branch,[p(.42+j/90*.58) for j in range(91)],.045,color,3)
    pulses=[]
    for branch,color in [(-1,m['blue']),(0,m['white']),(1,m['orange'])]:
        for lane in (-2,2):
            p=lambda u,branch=branch,lane=lane:split_path(u,branch,lane*.115)
            obj=curve('Selected route pulse %d %d'%(branch,lane),[p(j/40*.07) for j in range(41)],.047,color,3)
            pulses.append((obj,p,branch,lane))
    # Three modest end ferrules visually anchor each terminal at the back of the frame.
    for branch in (-1,0,1):
        p=split_path(.97,branch)
        ferrule=box('Outlet trim %d'%branch,(p[0],p[1],p[2]-.06),(1.13,.32,.30),m['steel'],.07)
    area('Hero long strip',(-5,-3,8),(0,0,0),(.78,.88,1),1100,9,.8)
    area('Blue edge',(5,3,4),(0,0,0),(.25,.48,1),550,6,.75)
    area('Amber edge',(-5,6,3),(0,0,0),(1,.42,.14),350,6,.4)
    area('Silk top',(0,4,10),(0,0,0),(.8,.9,1),600,7,4)
    c=camera((8,-11,11),(0,.5,0),43,6)
    def update(t):
        q=clamp(t/3)
        orient_camera(c,(mix(8.6,7.8,q),mix(-11.5,-9.9,q),mix(11.8,10.8,q)),(0,mix(.3,.8,q),.1))
        for obj,p,branch,lane in pulses:
            u=(.13+t*.24+branch*.045+lane*.035)%1
            set_curve(obj,[p(clamp(u+j/40*.085)) for j in range(41)])
    return update


def sigil_scene(m):
    # Four connected points and a wand echo the existing icon without replacing it.
    nodes=[(-1.25,.35,0),(.2,1.20,0),(1.35,-.15,0),(-.10,-1.12,0)]
    for i,p in enumerate(nodes):
        sphere('Network terminal %d'%i,p,.105,m['bright'])
    for a,b in [(0,1),(1,2),(2,3),(3,0),(1,3)]:
        p,q=nodes[a],nodes[b]
        curve('Fine network connection',[(mix(p[0],q[0],j/30),mix(p[1],q[1],j/30),.02) for j in range(31)],.012,m['steel'],2)
    line=[]
    for j in range(151):
        u=j/150
        a=mix(-.85*math.pi,1.85*math.pi,u)
        r=.9+.24*math.sin(u*TAU)
        line.append((math.cos(a)*r,math.sin(a)*r*.57,.15+.2*u))
    curve('Deliberate routing gesture',line,.032,m['bright'],4)
    curve('Wand',[(-1.25,-1.55,.1),(-.65,-.58,.12)],.055,m['bright'],4)
    center=(-.64,-.55,.13)
    for k in range(6):
        a=k*math.pi/3
        curve('Wand spark',[center,(center[0]+math.cos(a)*.27,center[1]+math.sin(a)*.27,center[2])],.012,m['white'],2)
    studio_lights(scale=.7)
    c=camera((.7,-2.6,16),(0,0,0),55,0)
    def update(t):
        q=clamp(t/1.5)
        orient_camera(c,(mix(.75,.3,q),mix(-2.6,-2.2,q),mix(16,25,q)),(0,0,0))
    return update


BUILDERS={
    'fiber':fiber_scene,
    'fiber-end':fiber_end_scene,
    'terrain':terrain_scene,
    'slice':slice_scene,
    'splitter':splitter_scene,
    'sigil':sigil_scene,
}


def main():
    argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--shot',choices=BUILDERS,required=True)
    p.add_argument('--time',type=float,default=0)
    p.add_argument('--range',dest='frame_range')
    p.add_argument('--fps',type=float,default=24)
    p.add_argument('--width',type=int,default=1280)
    p.add_argument('--out',required=True)
    p.add_argument('--engine',choices=['BLENDER_EEVEE_NEXT','CYCLES'],default='BLENDER_EEVEE_NEXT')
    p.add_argument('--samples',type=int,default=24)
    p.add_argument('--threads',type=int,default=4)
    p.add_argument('--skip-existing',action='store_true')
    p.add_argument('--save-blend')
    args=p.parse_args(argv)
    begin=time.monotonic()
    mats=base_scene(args.engine,args.width,args.samples,args.threads)
    updater=BUILDERS[args.shot](mats)
    bpy.context.scene.render.fps=round(args.fps)
    frames=None
    if args.frame_range:
        first,last=map(int,args.frame_range.split(':'))
        if first<0 or last<=first:
            p.error('--range must be a positive half-open FIRST:LAST range')
        frames=range(first,last)
        Path(args.out).mkdir(parents=True,exist_ok=True)
    else:
        Path(args.out).parent.mkdir(parents=True,exist_ok=True)
    print('MAGICNET_SETUP',args.shot,bpy.context.scene.render.engine,'seconds',round(time.monotonic()-begin,3),flush=True)
    if args.save_blend:
        updater(args.time)
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(args.save_blend).resolve()))
    for frame in frames if frames is not None else [None]:
        path=args.out if frame is None else str(Path(args.out)/('frame-%05d.png'%frame))
        if args.skip_existing and Path(path).is_file():
            print('MAGICNET_REUSED',args.shot,frame,path,flush=True)
            continue
        current=args.time if frame is None else frame/args.fps
        updater(current)
        bpy.context.view_layer.update()
        bpy.context.scene.render.filepath=str(Path(path).resolve())
        started=time.monotonic()
        bpy.ops.render.render(write_still=True)
        if frame is None or frame == (frames.start if frames is not None else None):
            try:
                import gpu
                print('MAGICNET_DEVICE',gpu.platform.renderer_get(),gpu.platform.vendor_get(),gpu.platform.backend_type_get(),flush=True)
            except Exception as exc:
                print('MAGICNET_DEVICE unavailable',type(exc).__name__,flush=True)
        print('MAGICNET_FRAME',args.shot,frame if frame is not None else current,path,'seconds',round(time.monotonic()-started,3),flush=True)


if __name__=='__main__':
    main()
