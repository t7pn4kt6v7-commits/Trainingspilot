import os,bpy,importlib
def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d=bpy.utils.user_resource('EXTENSIONS',path='user_default',create=True)
    if not os.path.exists(d+'/mpfb'): os.symlink('/tmp/mh/mpfb2/src/mpfb',d+'/mpfb')
    import addon_utils
    P='bl_ext.user_default.mpfb'; m=addon_utils.enable(P,default_set=True); assert m,'Addon'
    return lambda s,c:getattr(importlib.import_module(P+'.services.'+s),c)
