"""Generate editable, original 3D reconstructions for the Lake Nyos episode."""
import argparse
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector, noise

FPS = 24
TAU = math.tau
rng = random.Random(1986)


def args():
    p = argparse.ArgumentParser()
    p.add_argument('--shot',choices=('window','lake','valley','day'),required=True)
    p.add_argument('--size',type=int,default=960)
    p.add_argument('--frames',type=int,required=True)
    p.add_argument('--still',type=int)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--blend',type=Path)
    p.add_argument('--stride',type=int,default=1)
    p.add_argument('--engine',choices=('eevee','cycles'),default='cycles')
    p.add_argument('--samples',type=int,default=12)
    return p.parse_args(sys.argv[sys.argv.index('--')+1:])


def mat(name, color, roughness=.8):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=roughness
    return m


def textured(name, colors, scale, bump, stretch=(1,1,1), roughness=.8):
    m=mat(name,colors[0],roughness)
    n=m.node_tree.nodes
    l=m.node_tree.links
    p=n.get('Principled BSDF')
    coordinates=n.new('ShaderNodeTexCoord')
    mapping=n.new('ShaderNodeVectorMath')
    mapping.operation='MULTIPLY'
    mapping.inputs[1].default_value=stretch
    l.new(coordinates.outputs['Object'],mapping.inputs[0])
    texture=n.new('ShaderNodeTexNoise')
    texture.inputs['Scale'].default_value=scale
    texture.inputs['Detail'].default_value=4
    l.new(mapping.outputs[0],texture.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.21
    ramp.color_ramp.elements[0].color=(*colors[0],1)
    ramp.color_ramp.elements[1].position=.83
    ramp.color_ramp.elements[1].color=(*colors[1],1)
    l.new(texture.outputs['Fac'],ramp.inputs[0])
    l.new(ramp.outputs[0],p.inputs['Base Color'])
    normal=n.new('ShaderNodeBump')
    normal.inputs['Strength'].default_value=.47
    normal.inputs['Distance'].default_value=bump
    l.new(texture.outputs['Fac'],normal.inputs['Height'])
    l.new(normal.outputs[0],p.inputs['Normal'])
    return m


def mesh(name, verts, faces, material, smooth=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.update()
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(material)
    if smooth:
        for poly in data.polygons:
            poly.use_smooth=True
    return obj


def box(name, location, scales, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=location)
    o=bpy.context.object
    o.name=name
    o.dimensions=scales
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material)
    if bevel:
        b=o.modifiers.new('Worn edges','BEVEL')
        b.width=bevel
        b.segments=2
    return o


def world(day):
    tree=bpy.context.scene.world.node_tree
    n,l=tree.nodes,tree.links
    coords=n.new('ShaderNodeTexCoord')
    xyz=n.new('ShaderNodeSeparateXYZ')
    # The world shader's normal faces into the dome.
    l.new(coords.outputs['Normal'],xyz.inputs[0])
    ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.0
    ramp.color_ramp.elements[1].position=.80
    ramp.color_ramp.elements[0].color=(.42,.51,.58,1) if day else (.19,.28,.40,1)
    ramp.color_ramp.elements[1].color=(.12,.27,.54,1) if day else (.010,.027,.077,1)
    positive=n.new('ShaderNodeMath')
    positive.operation='MULTIPLY'
    positive.inputs[1].default_value=-1
    l.new(xyz.outputs['Z'],positive.inputs[0])
    l.new(positive.outputs[0],ramp.inputs[0])
    b=n.get('Background')
    l.new(ramp.outputs[0],b.inputs[0])
    b.inputs['Strength'].default_value=.45 if day else .28


def elevation(x,y):
    # Irregular crater. The south-west watershed provides a lower route into the valley.
    theta=math.atan2(y/37,x/47)
    r=math.hypot(x/47,y/37)
    rim=.24*math.sin(3*theta+.5)+.12*math.cos(7*theta)
    fine=noise.fractal(Vector((x*.082,y*.082,1.71)),1.02,2,4,noise_basis='PERLIN_ORIGINAL')
    broad=noise.fractal(Vector((x*.023,y*.023,5.25)),1.11,2,3,noise_basis='PERLIN_ORIGINAL')
    saddle=math.exp(-((x+44)/16)**2-((y+20)/20)**2)
    inner=-7+12/(1+math.exp(max(-80,min(80,-15*(r-.83-rim*.23)))))
    ridge=math.exp(-((r-1.11-rim)/.31)**2)*(16+9*math.sin(theta*2+.6)+7*broad)
    outer=max(0,min(1,(r-1.05)*1.4))
    return inner+ridge*(1-.78*saddle)+outer*(7+18*broad)+fine*4.4


def terrain():
    ground=textured('Weathered lava, grass and basalt',
                    ((.044,.062,.025),(.175,.208,.080)),1.7,.45)
    size=201
    vs=[]
    for j in range(size):
        y=(j-(size-1)/2)*1.48
        for i in range(size):
            x=(i-(size-1)/2)*1.48
            vs.append((x,y,elevation(x,y)))
    fs=[(j*size+i,j*size+i+1,(j+1)*size+i+1,(j+1)*size+i)
        for j in range(size-1) for i in range(size-1)]
    mesh('Crater terrain and catchment',vs,fs,ground,True)


def canopy():
    m=textured('Wet broadleaf canopy',((.008,.022,.010),(.065,.106,.029)),3.2,.18)
    vs=[]
    fs=[]
    angles=10
    bands=5
    # Rounded clustered crowns with an irregular silhouette and a visible trunk.
    normals=[(math.cos(j*TAU/angles)*math.sin(i*math.pi/bands),
              math.sin(j*TAU/angles)*math.sin(i*math.pi/bands),
              math.cos(i*math.pi/bands))
             for i in range(1,bands) for j in range(angles)]
    bottom=(bands-1)*angles
    normals.extend(((0,0,-1),(0,0,1)))
    faces=[(bottom+1,j,(j+1)%angles) for j in range(angles)]
    faces.extend((i*angles+j,(i+1)*angles+j,(i+1)*angles+(j+1)%angles,i*angles+(j+1)%angles)
                 for i in range(bands-2) for j in range(angles))
    faces.extend((bottom,(bands-2)*angles+(j+1)%angles,(bands-2)*angles+j)
                 for j in range(angles))
    bark=mat('Bark',(.045,.033,.021))
    stems=[]
    stem_faces=[]
    for _ in range(2500):
        x,y=rng.uniform(-140,140),rng.uniform(-140,140)
        z=elevation(x,y)
        if z<.55 or (x<-58 and y<-29 and rng.random()<.48):
            continue
        s=rng.uniform(.36,1.42)
        trunk=len(stems)
        stems.extend((x+math.cos(i*TAU/5)*s*width,
                      y+math.sin(i*TAU/5)*s*width,z+height*s)
                     for height,width in ((0,.12),(1.6,.075)) for i in range(5))
        stem_faces.extend(tuple(trunk+k for k in (i,(i+1)%5,(i+1)%5+5,i+5)) for i in range(5))
        for dx,dy,dz in ((0,0,.4),(.68,.30,.15),(-.54,-.48,.18),(-.09,.65,.0)):
            base=len(vs)
            radial=[rng.uniform(.82,1.20) for _ in normals]
            vs.extend((x+(u*rad+dx)*s,y+(v*rad+dy)*s,z+(1.54+dz+w*.73*rad)*s)
                      for (u,v,w),rad in zip(normals,radial))
            fs.extend(tuple(base+i for i in face) for face in faces)
    mesh('Trunks in the catchment',stems,stem_faces,bark,True)
    mesh('Broadleaf trees in the catchment',vs,fs,m,True)


def water(frames):
    m=mat('Water with wind-driven ripples',(.012,.036,.041),.13)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Metallic'].default_value=.28
    p.inputs['IOR'].default_value=1.333
    nodes=m.node_tree.nodes
    links=m.node_tree.links
    coords=nodes.new('ShaderNodeTexCoord')
    scale=nodes.new('ShaderNodeVectorMath')
    scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(.51,2.6,1)
    links.new(coords.outputs['Object'],scale.inputs[0])
    wave=nodes.new('ShaderNodeTexNoise')
    wave.noise_dimensions='4D'
    wave.inputs['Scale'].default_value=1.55
    wave.inputs['Detail'].default_value=3
    links.new(scale.outputs[0],wave.inputs['Vector'])
    wave.inputs['W'].default_value=0
    wave.inputs['W'].keyframe_insert('default_value',frame=1)
    wave.inputs['W'].default_value=frames/FPS*.22
    wave.inputs['W'].keyframe_insert('default_value',frame=frames)
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.43
    bump.inputs['Distance'].default_value=.19
    links.new(wave.outputs['Fac'],bump.inputs['Height'])
    links.new(bump.outputs[0],p.inputs['Normal'])
    # Small irregular shoreline is generated by the intersection of ground and water.
    mesh('Lake surface',[(-58,-48,0),(58,-48,0),(58,48,0),(-58,48,0)],[(0,1,2,3)],m)


def sun(name,rot,energy,color,angle):
    data=bpy.data.lights.new(name,'SUN')
    data.energy=energy
    data.color=color
    data.angle=angle
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    obj.rotation_euler=rot


def area(name, pos,target,power,size,color):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    data.color=color
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    obj.location=pos
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()


def night_fog(frames, shot):
    # Weather haze is a visual aid. It is not physical CO2 color.
    m=bpy.data.materials.new('Wind-driven ground haze')
    m.use_nodes=True
    tree=m.node_tree
    nodes,links=tree.nodes,tree.links
    nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial')
    transparent=nodes.new('ShaderNodeBsdfTransparent')
    light=nodes.new('ShaderNodeEmission')
    light.inputs['Color'].default_value=(.16,.22,.25,1)
    light.inputs['Strength'].default_value=.62
    mix=nodes.new('ShaderNodeMixShader')
    links.new(transparent.outputs[0],mix.inputs[1])
    links.new(light.outputs[0],mix.inputs[2])
    links.new(mix.outputs[0],out.inputs['Surface'])
    coords=nodes.new('ShaderNodeTexCoord')
    separate=nodes.new('ShaderNodeSeparateXYZ')
    links.new(coords.outputs['UV'],separate.inputs[0])
    wave=nodes.new('ShaderNodeTexNoise')
    wave.noise_dimensions='4D'
    wave.inputs['Scale'].default_value=4.2
    wave.inputs['Detail'].default_value=4.4
    links.new(coords.outputs['UV'],wave.inputs['Vector'])
    wave.inputs['W'].default_value=0
    wave.inputs['W'].keyframe_insert('default_value',frame=1)
    wave.inputs['W'].default_value=.75
    wave.inputs['W'].keyframe_insert('default_value',frame=frames)
    falloff=nodes.new('ShaderNodeVectorMath')
    falloff.operation='DISTANCE'
    falloff.inputs[1].default_value=(.5,.5,0)
    links.new(coords.outputs['UV'],falloff.inputs[0])
    ramp=nodes.new('ShaderNodeMapRange')
    ramp.inputs['From Min'].default_value=.07
    ramp.inputs['From Max'].default_value=.53
    ramp.inputs['To Min'].default_value=.36 if shot=='valley' else .23
    ramp.inputs['To Max'].default_value=0
    links.new(falloff.outputs['Value'],ramp.inputs[0])
    mul=nodes.new('ShaderNodeMath')
    mul.operation='MULTIPLY'
    links.new(ramp.outputs[0],mul.inputs[0])
    links.new(wave.outputs['Fac'],mul.inputs[1])
    links.new(mul.outputs[0],mix.inputs[0])
    if hasattr(m,'surface_render_method'):
        m.surface_render_method='BLENDED'
    for i in range(6):
        x,y=(-48+i*12,-21-i*4) if shot=='valley' else (-31+i*11,-10-i*3)
        z=max(1,elevation(x,y))+.65+i*.23
        bpy.ops.mesh.primitive_plane_add(size=1,location=(x,y,z))
        o=bpy.context.object
        o.name=f'Low plume layer {i+1}'
        o.dimensions=(48+i*5,20+i*3,0)
        o.rotation_euler.z=.22
        o.data.materials.append(m)
        o.keyframe_insert('location',frame=1)
        o.location.x-=6+i*.4
        o.location.y-=4+i*.5
        o.keyframe_insert('location',frame=frames)


def window(frames):
    y=-79
    z=39.8
    wood=textured('Grain and aged mahogany',((.030,.015,.008),(.217,.094,.035)),5.4,.025,(16,.9,.42),.59)
    concrete=textured('Weathered interior plaster',((.042,.033,.024),(.124,.091,.063)),11,.028)
    metal=mat('Weathered latch iron',(.084,.067,.048),.39)
    box('Left wall',(-3.6,y,z),(4.5,.37,4.6),concrete,.022)
    box('Right wall',(3.6,y,z),(4.5,.37,4.6),concrete,.022)
    box('Above opening',(0,y,z+1.80),(3.8,.37,1.84),concrete,.02)
    box('Below opening',(0,y,z-1.71),(3.8,.37,1.84),concrete,.02)
    for x in (-1.28,1.28):
        box('Window jamb',(x,y-.15,z),(.15,.43,1.95),wood,.017)
    for q in (-.87,.93):
        box('Lintel and sill',(0,y-.15,z+q),(2.70,.57,.15),wood,.016)
    pivot=bpy.data.objects.new('Window shutter hinge',None)
    bpy.context.collection.objects.link(pivot)
    pivot.location=(-1.19,y+.08,z)
    for i in range(7):
        o=box('Shutter board',(.08+i*.167,0,0),(.160,.085,1.69),wood,.008)
        o.parent=pivot
    for v in (-.59,.53):
        o=box('Shutter brace',(.583,-.06,v),(1.17,.064,.13),wood,.007)
        o.parent=pivot
    o=box('Latch on shutter',(1.02,-.096,-.1),(.15,.056,.055),metal,.012)
    o.parent=pivot
    for frame,angle in ((1,0),(17,0),(29,-9),(63,-94),(74,-104),(86,-100),(frames,-100)):
        if frame<=frames:
            pivot.rotation_euler.z=math.radians(angle)
            pivot.keyframe_insert('rotation_euler',frame=frame)
    area('Warm light inside the room',(2.4,-83,40.9),(-1,-79,39.5),152,3,(1,.56,.30))
    area('Cool spill at the window',(0,-76,42),(0,-79,39.3),90,3,(.38,.58,1))
    return ((.26,-82.55,39.82),(.07,-81.57,39.65),(0,-55,36.8),32)


def pipe():
    m=textured('Oxidized steel',((.025,.040,.042),(.21,.25,.23)),8,.04,roughness=.36)
    x,y=-19,-8
    for name,p,r,depth in [('Degassing pipe',(x,y,1.7),.20,3.8),('Floating collar',(x,y,.03),1.7,.28),
                           ('Outlet flange',(x,y,3.64),.33,.16)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=depth,location=p)
        o=bpy.context.object
        o.name=name
        o.data.materials.append(m)
    spray=mat('Water beads',(.58,.71,.73),.16)
    for i in range(96):
        phase=rng.random()
        angle=rng.random()*TAU
        speed=rng.uniform(.55,2.1)
        period=rng.uniform(.95,1.05)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=rng.uniform(.025,.073))
        o=bpy.context.object
        o.name='Degassing water bead'
        o.data.materials.append(spray)
        # Repeated ballistic droplets. Reset occurs at the outlet inside the plume.
        for f in range(1,bpy.context.scene.frame_end+1,2):
            t=(phase+f/FPS/period)%1
            o.location=(x+math.cos(angle)*t*speed,y+math.sin(angle)*t*speed,3.65+7.8*t-7.9*t*t)
            o.keyframe_insert('location',frame=f)


def camera(start,end,look,lens,frames):
    data=bpy.data.cameras.new('Documentary camera')
    obj=bpy.data.objects.new('Documentary camera',data)
    bpy.context.collection.objects.link(obj)
    bpy.context.scene.camera=obj
    data.lens=lens
    data.clip_end=850
    for frame,point in ((1,start),(frames,end)):
        obj.location=point
        obj.rotation_euler=(Vector(look)-obj.location).to_track_quat('-Z','Y').to_euler()
        obj.keyframe_insert('location',frame=frame)
        obj.keyframe_insert('rotation_euler',frame=frame)


def main():
    a=args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.world=bpy.data.worlds.new('Atmosphere')
    s.world.use_nodes=True
    s.frame_end=a.frames
    s.frame_step=a.stride
    if a.engine=='cycles':
        s.render.engine='CYCLES'
        s.cycles.samples=a.samples
        s.cycles.use_denoising=False
        s.cycles.max_bounces=2
        s.cycles.diffuse_bounces=1
        s.cycles.glossy_bounces=1
        s.cycles.use_light_tree=False
        s.cycles.transparent_max_bounces=6
    else:
        s.render.engine='BLENDER_EEVEE_NEXT'
        s.eevee.taa_render_samples=a.samples
    s.render.use_persistent_data=True
    s.render.resolution_x=a.size
    s.render.resolution_y=round(a.size*9/16)
    s.render.resolution_percentage=100
    s.render.fps=FPS
    s.render.threads_mode='FIXED'
    s.render.threads=3
    s.render.image_settings.file_format='PNG'
    s.render.filepath=str(a.output) if a.still else str(a.output)+'/'
    s.view_settings.view_transform='AgX'
    s.view_settings.exposure=-.08
    day=a.shot=='day'
    world(day)
    terrain()
    canopy()
    water(a.frames)
    sun('Sun through haze' if day else 'Moonlight',(.48,-.52,-.65),1.6 if day else .70,
        (1,.87,.70) if day else (.45,.64,1),.115)
    sun('Diffuse sky fill',(-.49,.61,.8),.42 if day else .31,(.55,.72,1),.42)
    if not day:
        night_fog(a.frames,a.shot)
    if a.shot=='window':
        preset=window(a.frames)
    elif a.shot=='lake':
        preset=((-63,-76,50),(-53,-70,43),(1,3,2),33)
    elif a.shot=='valley':
        preset=((-99,-42,33),(-88,-50,29),(-34,-22,5),38)
    else:
        pipe()
        preset=((-11,-24,6.1),(-10,-19,5.2),(-19,-8,2.7),43)
    camera(*preset,a.frames)
    s.frame_set(a.still or 1)
    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(a.blend))
    if a.still:
        bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)


if __name__=='__main__':
    main()
