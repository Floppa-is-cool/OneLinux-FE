"""Reproduce the two GLSL fixes from a read-only extraction of elementary's libgala."""
from pathlib import Path
import subprocess as sp
lib='out/fs/usr/lib/aarch64-linux-gnu/libgala.so.0'
for name in ['box-blur.frag','rounded-corners.frag']:
    shader=sp.check_output(['gresource','extract',lib,'/io/elementary/desktop/gala/shaders/'+name],text=True)
    if name.startswith('box'):
        assert shader.count('STEP * i;')==shader.count('sum / count;')==1
        shader=shader.replace('STEP * i;', 'STEP * float(i);').replace('sum / count;', 'sum / float(count);')
    else:
        assert shader.count('clip_radius')==7
        shader=shader.replace('clip_radius','float(clip_radius)').replace('int float(clip_radius);','int clip_radius;')
        # The spec does not define smoothstep for edge0 >= edge1.
        shader=shader.replace('return smoothstep (outer_radius, inner_radius,','return 1.0 - smoothstep (inner_radius, outer_radius,')
    Path('gpu/shaders',name).write_text(shader.replace(' */',' * One Elementary 0.16: explicit GLSL 1.10 conversions and ordered edges where applicable.\n */',1))
