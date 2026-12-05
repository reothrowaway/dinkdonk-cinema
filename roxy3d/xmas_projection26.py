"""Camera-registered paint and modeled velvet, pine and light strings for the fixed set."""
import json
import math
import random

import bpy
import numpy as np
from mathutils import Vector

from build_blockout_xmas01 import OUT
from xmas_geometry26 import Mesh, UP, material

# Positions for tracing the artwork are measured in a 960 x 540 camera view.
class Paint:
    def __init__(self, scene, concept):
        self.scene=scene
        self.cam=scene.camera
        self.frame=self.cam.data.view_frame(scene=scene)
        self.span=Vector((max(p.x for p in self.frame)-min(p.x for p in self.frame),
                          max(p.y for p in self.frame)-min(p.y for p in self.frame)))
        self.origin=Vector((min(p.x for p in self.frame),max(p.y for p in self.frame)))
        self.front=self.cam.matrix_world.to_quaternion()@UP
        self.image=bpy.data.images.load(str(OUT/f'concept-{concept}03.png'),check_existing=True)
        self.image.colorspace_settings.name='AgX Base sRGB'
        self.image.pack()
        self.aud=concept=='up'
        self.night=None
        if self.aud:
            self.night=bpy.data.images.load(str(OUT/'concept-down03.png'),check_existing=True)
            self.night.colorspace_settings.name='AgX Base sRGB'
            self.night.pack()
        self.receiver=bpy.data.collections.new('Christmas | painted fabric and branches')
        self.paints={}
        self.cloth={}
        self.rng=random.Random(2603)
        self.lamp=material('handblown warm-white minis',(1,.54,.16),.24,.1,4.0)
        self.lenses=Mesh()

    def at(self,x,y,plane):
        axis,at=plane
        origin=self.cam.matrix_world@Vector((self.origin.x+x/960*self.span.x,
                                             self.origin.y-y/540*self.span.y,0))
        return origin+self.front*((at-origin[axis])/self.front[axis])

    def uv(self,ob):
        data=ob.data
        uv=data.uv_layers.get('Christmas paint') or data.uv_layers.new(name='Christmas paint')
        coords=np.empty(len(data.vertices)*3,np.float32)
        data.vertices.foreach_get('co',coords)
        matrix=np.array(self.cam.matrix_world.inverted()@ob.matrix_world)
        xy=coords.reshape(-1,3)@matrix[:2,:3].T+matrix[:2,3]
        xy[:,0]=(xy[:,0]-self.origin.x)/self.span.x
        xy[:,1]=(xy[:,1]-self.origin.y)/self.span.y+1
        idx=np.empty(len(data.loops),np.int32)
        data.loops.foreach_get('vertex_index',idx)
        uv.data.foreach_set('uv',xy[idx].astype(np.float32).ravel())

    def underpaint(self,state):
        if state not in self.cloth:
            im=bpy.data.images.load(str(OUT/'a26'/f'fabric-{state}03.png'),check_existing=True)
            im.colorspace_settings.name='AgX Base sRGB'
            im.pack()
            self.cloth[state]=im
        return self.cloth[state]

    def reflectance(self,nt,coord,color,state):
        path=OUT/'a26'/f'irradiance-{state}03.exr'
        if not path.exists():
            return color
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(path),check_existing=True)
        if not tex.image.packed_file:
            tex.image.pack()
        nt.links.new(coord,tex.inputs['Vector'])
        floor=nt.nodes.new('ShaderNodeVectorMath')
        floor.operation='MAXIMUM'
        floor.inputs[1].default_value=(.24,.24,.24)
        nt.links.new(tex.outputs['Color'],floor.inputs[0])
        dye=nt.nodes.new('ShaderNodeVectorMath')
        dye.operation='DIVIDE'
        nt.links.new(color,dye.inputs[0])
        nt.links.new(floor.outputs[0],dye.inputs[1])
        return dye.outputs[0]

    def shader(self,kind):
        if kind in self.paints:
            return self.paints[kind]
        mat=material('camera paint | '+kind,(.18,.18,.18))
        self.paints[kind]=mat
        nt=mat.node_tree
        base=nt.nodes.get('Principled BSDF')
        coord=nt.nodes.new('ShaderNodeUVMap')
        coord.uv_map='Christmas paint'
        tex=nt.nodes.new('ShaderNodeTexImage')
        cloth=kind in ('acoustic cloth wash','seat and aisle fabric','stage carpet')
        tex.image=self.underpaint('up') if cloth else self.image
        tex.extension='CLIP'
        nt.links.new(coord.outputs['UV'],tex.inputs['Vector'])
        pigment=tex.outputs['Color']
        if self.aud:
            pigment=self.reflectance(nt,coord.outputs['UV'],pigment,'up')
        if cloth:
            night=nt.nodes.new('ShaderNodeTexImage')
            night.image=self.underpaint('down')
            nt.links.new(coord.outputs['UV'],night.inputs['Vector'])
            night_dye=self.reflectance(nt,coord.outputs['UV'],night.outputs['Color'],'down')
            dim=nt.nodes.new('ShaderNodeMixRGB')
            nt.links.new(pigment,dim.inputs[1])
            nt.links.new(night_dye,dim.inputs[2])
            for frame,fac in [(1,0),(2,1)]:
                dim.inputs[0].default_value=fac
                dim.inputs[0].keyframe_insert(data_path='default_value',frame=frame)
            pigment=dim.outputs[0]
        nt.links.new(pigment,base.inputs['Base Color'])
        base.inputs['Roughness'].default_value=.18 if kind=='wet slush' else .79
        base.inputs['Specular IOR Level'].default_value=.14
        if kind=='packed powder':
            base.inputs['Subsurface Weight'].default_value=.15
            base.inputs['Subsurface Scale'].default_value=.025
            noise=nt.nodes.new('ShaderNodeTexNoise')
            noise.inputs['Scale'].default_value=210
            bump=nt.nodes.new('ShaderNodeBump')
            bump.inputs['Strength'].default_value=.16
            bump.inputs['Distance'].default_value=.006
            nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
            nt.links.new(bump.outputs['Normal'],base.inputs['Normal'])
        # Exterior artwork includes captured indirect light, with physical powder and gloss mixed in.
        # In the auditorium the paint is entirely diffuse and actually sees the animated house rig.
        if self.aud:
            paint=nt.nodes.new('ShaderNodeBsdfDiffuse')
            paint.inputs['Normal'].default_value=self.front
        else:
            paint=nt.nodes.new('ShaderNodeEmission')
            paint.inputs['Strength'].default_value=1.14 if kind=='packed powder' else .91
        nt.links.new(pigment,paint.inputs['Color'])
        mix=nt.nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value=.96 if self.aud else .90
        nt.links.new(base.outputs[0],mix.inputs[1])
        nt.links.new(paint.outputs[0],mix.inputs[2])
        surface=mix.outputs[0]
        if self.aud and kind=='miniature glass lenses':
            # Separate the incandescent lens pixels in the night reference from the diffuse pine.
            night=nt.nodes.new('ShaderNodeTexImage')
            night.image=self.night
            nt.links.new(coord.outputs['UV'],night.inputs['Vector'])
            ramp=nt.nodes.new('ShaderNodeValToRGB')
            ramp.color_ramp.elements[0].position=.16
            ramp.color_ramp.elements[1].position=.58
            nt.links.new(night.outputs['Color'],ramp.inputs[0])
            lit=nt.nodes.new('ShaderNodeEmission')
            nt.links.new(night.outputs['Color'],lit.inputs['Color'])
            nt.links.new(ramp.outputs['Color'],lit.inputs['Strength'])
            add=nt.nodes.new('ShaderNodeAddShader')
            nt.links.new(surface,add.inputs[0])
            nt.links.new(lit.outputs[0],add.inputs[1])
            surface=add.outputs[0]
        nt.links.new(surface,nt.nodes.get('Material Output').inputs['Surface'])
        return mat

    def coat(self,ob,kind):
        self.uv(ob)
        ob.data.materials.clear()
        ob.data.materials.append(self.shader(kind))
        if self.aud:
            self.receiver.objects.link(ob)
        return ob

    def stroke(self,coll,name,points,widths,plane,kind='woven pine',bulbs=False):
        """A pendant band of elliptical cross-section, attached to its physical wall or fascia."""
        pts=[Vector(p) for p in points]
        widths=[widths]*len(pts) if isinstance(widths,(int,float)) else widths
        path=[]
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            n=max(1,math.ceil((b-a).length/2.5))
            for j in range(n):
                path.append((a.lerp(b,j/n),widths[i]+(widths[i+1]-widths[i])*j/n))
        path.append((pts[-1],widths[-1]))
        rows=[]
        for i,(c,w) in enumerate(path):
            d=(path[min(len(path)-1,i+1)][0]-path[max(0,i-1)][0]).normalized()
            side=Vector((-d.y,d.x))
            row=[]
            for j in range(12):
                angle=math.tau*j/12
                xy=c+side*(w*math.cos(angle)*self.rng.uniform(.94,1.05))
                row.append(self.at(*xy,plane)+self.front*(.025+w/48*math.sin(angle)))
            rows.append(row)
            if bulbs and i%3==1 and not self.aud:
                xy=c+side*w*(.55 if i%2 else -.55)
                at=self.at(*xy,plane)+self.front*(.045+w/43)
                self.lenses.oval(at,(.014,.014,.017),self.lamp,8,4)
        mesh=Mesh()
        mesh.rings(rows,self.shader(kind))
        ob=mesh.finish(name,coll)
        ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
        return self.coat(ob,kind)

    def bow(self,coll,at,scale,plane):
        x,y=at
        for sign in (-1,1):
            self.stroke(coll,'folded velvet loop',[(x,y),(x+sign*scale*.43,y-scale*.22),
                        (x+sign*scale*.82,y-scale*.28),(x+sign*scale*.78,y+scale*.12),(x,y)],
                        [1.4,scale*.21,scale*.26,scale*.18,1.4],plane,'velvet bows')
            self.stroke(coll,'notched ribbon tail',[(x,y),(x+sign*scale*.24,y+scale*.65),
                        (x+sign*scale*.30,y+scale*1.35)],[scale*.15,scale*.25,scale*.19],plane,'velvet bows')

    def fit_auditorium_lenses(self,coll):
        self.scene.frame_set(1)
        bpy.context.view_layer.update()
        deps=bpy.context.evaluated_depsgraph_get()
        glass=Mesh()
        for x,y,radius in json.loads((OUT/'a26'/'bulbs03.json').read_bytes()):
            origin=self.cam.matrix_world@Vector((self.origin.x+x/960*self.span.x,
                                                self.origin.y-y/540*self.span.y,0))
            hit,pos,normal,index,ob,_=self.scene.ray_cast(deps,origin,-self.front)
            if not hit or not ob or not ob.data.materials:
                continue
            if not any(mat and mat.name.endswith(('woven pine','fir and ornaments')) for mat in ob.data.materials):
                continue
            r=radius*self.span.x/960*(1.28 if x>771 and y>281 else 1.0)
            glass.oval(pos+self.front*r*.32,(r,r,r),self.lamp,8,5)
        if glass.faces:
            self.coat(glass.finish('individually mounted incandescent glass lenses',coll),'miniature glass lenses')

    def end(self,coll):
        if self.lenses.faces:
            self.lenses.finish('individual warm miniature bulb lenses',coll)
        if self.aud:
            self.fit_auditorium_lenses(coll)
            sun=bpy.data.lights.new('Linked house fill on cloth and foliage','SUN')
            sun.use_shadow=False
            ob=bpy.data.objects.new(sun.name,sun)
            coll.objects.link(ob)
            ob.rotation_euler=self.cam.rotation_euler
            ob.light_linking.receiver_collection=self.receiver
            for frame,energy in [(1,3.45),(2,.48)]:
                sun.energy=energy
                sun.keyframe_insert(data_path='energy',frame=frame)
            self.scene.frame_set(1)
