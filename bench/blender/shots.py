"""Direct Blender scenes for the ten camera and layout exercises."""
import math
import bpy
from mathutils import Vector, Quaternion


def xyz(p):
    return Vector((p[0], -p[2], p[1]))


def box(name, center, size):
    bpy.ops.mesh.primitive_cube_add(size=1, location=xyz(center))
    obj = bpy.context.object
    obj.name = name
    obj.data.name = name + '_mesh'
    obj.dimensions = (size[0], size[2], size[1])
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj


def build(task_id):
    task_id = task_id.upper()
    if task_id not in {'S01', 'B09', 'F02', 'M01', 'M03', 'M05', 'M07', 'M11', 'M12', 'C01'}:
        raise ValueError(task_id)
    scene = bpy.context.scene
    scene.frame_start = 0
    scene.frame_end = 23
    scene.render.fps = 12
    scene.render.resolution_x = 480
    scene.render.resolution_y = 270
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = 1
    scene.render.pixel_aspect_y = 1
    objects = [box('ground', (0, -.1, 0), (20, .2, 20))]
    if task_id == 'S01':
        objects.append(box('top', (0, 1, 0), (2, .1, 1.2)))
        for i, (x, z) in enumerate(((-.85, -.45), (-.85, .45), (.85, -.45), (.85, .45)), 1):
            objects.append(box('leg' + str(i), (x, .475, z), (.1, .95, .1)))
        objects.append(box('cup', (.85, 1.17, .45), (.16, .24, .16)))
    elif task_id == 'B09':
        i = 1
        for x, count in ((-2, 1), (0, 2), (2, 3)):
            for level in range(count):
                objects.append(box('crate' + str(i), (x, level + .5, 0), (1.9, 1, 2)))
                i += 1
    else:
        objects.extend((box('left', (-3, 1.5, -4), (1, 3, 1)),
                        box('right', (3, 1, -4), (1, 2, 1))))
        if task_id == 'C01':
            objects.extend((box('L', (-.95, 1, 0), (.1, 2, .1)),
                            box('R', (.95, 1, 0), (.1, 2, .1)),
                            box('T', (0, 1.95, 0), (1.8, .1, .1)),
                            box('B', (0, .05, 0), (1.8, .1, .1)),
                            box('sign', (0, 1, -6), (2, 2, .1))))
        else:
            objects.extend((box('subject', (0, 1, 0), (1, 2, 1)),
                            box('back', (0, .4, -6), (10, .8, .4))))
    data = bpy.data.cameras.new('Camera')
    camera = bpy.data.objects.new('Camera', data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    data.type = 'PERSP'
    data.sensor_fit = 'VERTICAL'
    data.sensor_width = 36
    data.sensor_height = 24
    data.clip_start = .01
    data.clip_end = 200
    data.shift_x = data.shift_y = 0
    camera.rotation_mode = 'QUATERNION'
    base_lens = 12 / math.tan(math.radians(20))
    for f in range(24):
        t = f / 23
        scene.frame_set(f)
        eye = (0, 1, 8)
        target = (0, 1, 0)
        roll = 0
        lens = base_lens
        if task_id == 'S01':
            eye, target = (3, 3, 4), (0, .8, 0)
        elif task_id == 'B09':
            eye, target = (5, 4, 9), (0, 1.3, 0)
        elif task_id == 'F02':
            yaw = math.atan((480 / 270) * math.tan(math.radians(20)) / 3)
            target = (math.sin(yaw), 1, 8 - math.cos(yaw))
        elif task_id == 'M01':
            eye = (0, 1, 8 - 4 * t)
        elif task_id == 'M03':
            yaw = math.radians(-20 + 40 * t)
            target = (math.sin(yaw), 1, 8 - math.cos(yaw))
        elif task_id == 'M05':
            x = -2 + 4 * t
            eye, target = (x, 1, 8), (x, 1, 0)
        elif task_id == 'M07':
            angle = math.pi * t
            eye = (8 * math.sin(angle), 1, 8 * math.cos(angle))
        elif task_id == 'M11':
            lens = base_lens * (1 + t)
        elif task_id == 'M12':
            roll = math.radians(25 * t)
        elif task_id == 'C01':
            z = 3 + 3 * t
            eye = (0, 1, z)
            lens = (12 / math.tan(math.radians(25))) * z / 3
        camera.location = xyz(eye)
        direction = xyz(target) - camera.location
        camera.rotation_quaternion = direction.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), roll)
        data.lens = lens
        camera.keyframe_insert(data_path='location', frame=f)
        camera.keyframe_insert(data_path='rotation_quaternion', frame=f)
        data.keyframe_insert(data_path='lens', frame=f)
        for obj in objects:
            obj.keyframe_insert(data_path='location', frame=f)
            obj.keyframe_insert(data_path='rotation_euler', frame=f)
            obj.keyframe_insert(data_path='scale', frame=f)
    # Explicit samples at every output frame; linear interpolation between samples.
    for owner in [camera, data] + objects:
        animation = owner.animation_data
        if animation and animation.action:
            action = animation.action
            if hasattr(action, 'layers'):
                for layer in action.layers:
                    for strip in layer.strips:
                        for slot in action.slots:
                            bag = strip.channelbag(slot)
                            if bag:
                                for curve in bag.fcurves:
                                    for key in curve.keyframe_points:
                                        key.interpolation = 'LINEAR'
            elif hasattr(action, 'fcurves'):
                for curve in action.fcurves:
                    for key in curve.keyframe_points:
                        key.interpolation = 'LINEAR'
    scene.frame_set(0)
    bpy.context.view_layer.objects.active = camera
    return scene
