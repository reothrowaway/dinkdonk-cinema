"""Visible coverage prevents the rev08 ground corrections from coloring new geometry."""
from pathlib import Path
import sys
import bpy
ART=Path(__file__).resolve().parent
sys.path.insert(0,str(ART))
from winter_render26 import setup,capture
sc=bpy.context.scene
setup(sc)
sc.render.film_transparent=True
sc.render.image_settings.color_mode='RGBA'
sc.render.use_compositing=False
for ob in sc.objects:
    if ob.type in ('MESH','CURVE','FONT','META','SURFACE') and not ob.hide_render and ob.visible_camera:
        keep=ob.get('cloud_group') in ('xmas_tree','xmas_festoon') or any(c.name.startswith('Revision 09 |') for c in ob.users_collection)
        ob.is_holdout=not keep
capture(sc,'subjects',ART/'xmas/rev09',1280,12,denoise=False)
