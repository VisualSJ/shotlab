"""Alternate camera takes, sampled at each output frame."""
import math

from mathutils import Quaternion, Vector


def _xyz(p):
    return Vector((p[0], -p[2], p[1]))


def _smooth(t):
    return t * t * (3 - 2 * t)


def _orbit(eye, aim, angle):
    x, y, z = (eye[i] - aim[i] for i in range(3))
    c, s = math.cos(angle), math.sin(angle)
    return (aim[0] + c * x + s * z, aim[1] + y,
            aim[2] - s * x + c * z)


def _linear(owner):
    animation = owner.animation_data
    if not animation or not animation.action:
        return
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


def edit(scene, task_id):
    task_id = task_id.upper()
    if task_id not in {'S01', 'B09', 'F02', 'M01', 'M03', 'M05',
                       'M07', 'M11', 'M12', 'C01'}:
        raise ValueError(task_id)
    camera = scene.camera
    data = camera.data
    camera.animation_data_clear()
    data.animation_data_clear()
    camera.rotation_mode = 'QUATERNION'
    base_lens = 12 / math.tan(math.radians(20))
    for f in range(24):
        scene.frame_set(f)
        t = f / 23
        u = _smooth(t)
        eye, aim = (0, 1, 8), (0, 1, 0)
        lens, roll = base_lens, 0
        if task_id == 'S01':
            eye, aim = (3, 3.35, 4), (0, 1.15, 0)
        elif task_id == 'B09':
            aim = (0, 1.3, 0)
            eye = _orbit((5, 4, 9), aim, math.radians(-55) * u)
        elif task_id == 'F02':
            yaw = -math.atan((480 / 270) * math.tan(math.radians(20)) / 3)
            aim = (math.sin(yaw), 1, 8 - math.cos(yaw))
        elif task_id == 'M01':
            eye = (0, 1, 8 + (5.25 - 8) * _smooth(min(f / 17, 1)))
        elif task_id == 'M03':
            yaw = math.radians(-32 + 48 * u)
            aim = (math.sin(yaw), 1, 8 - math.cos(yaw))
        elif task_id == 'M05':
            x = -1.25 + 4 * u
            eye, aim = (x, 1, 8), (x, 1, 0)
        elif task_id == 'M07':
            angle = math.radians(-125) * _smooth(max(0, (f - 4) / 19))
            eye = _orbit(eye, aim, angle)
        elif task_id == 'M11':
            lens = base_lens * (1 + .65 * u)
        elif task_id == 'M12':
            roll = math.radians(-12 + 30 * u)
        elif task_id == 'C01':
            z = 3 + 4.5 * u
            eye = (0, 1, z)
            lens = (12 / math.tan(math.radians(25))) * z / 3
        camera.location = _xyz(eye)
        direction = _xyz(aim) - camera.location
        camera.rotation_quaternion = (
            direction.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), roll)
        )
        data.lens = lens
        camera.keyframe_insert(data_path='location', frame=f)
        camera.keyframe_insert(data_path='rotation_quaternion', frame=f)
        data.keyframe_insert(data_path='lens', frame=f)
    _linear(camera)
    _linear(data)
    scene.frame_set(0)
