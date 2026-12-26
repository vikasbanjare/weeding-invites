"""Joins the drawn pictures and the song. run: blender -b --factory-startup -P finish.py -- FRAMES SONG.mp3 OUT.mp4 COUNT"""
import bpy,sys,os
F,song,out,n=sys.argv[sys.argv.index('--')+1:]; n=int(n); S=bpy.context.scene; fs=[f'f_{i:04d}.png' for i in range(1,n+1)]; miss=[f for f in fs if not os.path.exists(F+'/'+f) or os.path.getsize(F+'/'+f)<200000]; assert not miss,(len(miss),miss[:5])
S.render.fps=60; se=S.sequence_editor_create(); st=se.strips.new_image('v',F+'/'+fs[0],1,1); [st.elements.append(f) for f in fs[1:]]; se.strips.new_sound('a',song,2,1); st.blend_type='ALPHA_OVER'
for f,a in((n-40,1.),(n,0.)): st.blend_alpha=a; st.keyframe_insert('blend_alpha',frame=f)
S.frame_start,S.frame_end=1,n; r=S.render; r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,100; S.view_settings.view_transform='Standard'; S.view_settings.look='None'; i=r.image_settings
if hasattr(i,'media_type'): i.media_type='VIDEO'
i.file_format='FFMPEG'; f=r.ffmpeg; f.format='MPEG4'; f.codec='H264'; f.constant_rate_factor='NONE'; f.video_bitrate=18000; f.maxrate=26000; f.minrate=0; f.buffersize=40000; f.gopsize=60; f.ffmpeg_preset='GOOD'; f.audio_codec='AAC'; f.audio_bitrate=256; f.audio_mixrate=48000
r.use_file_extension=False; r.filepath=out; bpy.ops.render.render(animation=True); print('JOINED',os.path.getsize(out))
