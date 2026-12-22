import math


_W = 1280
_H = 720
_FOCAL = 360.0 / math.tan(math.radians(26.0))


def _row_box(box, z, slope):
    x, y, bz, sx, sy, sz = box
    near = max(1e-9, z - bz - sz * 0.5)
    far = z - bz + sz * 0.5
    low_y, high_y = y - sy * 0.5 - 1.45, y + sy * 0.5 - 1.45
    if abs(slope) < 1e-15:
        if not low_y <= 0.0 <= high_y:
            return None
    else:
        a, b = low_y / slope, high_y / slope
        near = max(near, min(a, b))
        far = min(far, max(a, b))
    if far < near:
        return None
    return (x - sx * 0.5, x + sx * 0.5, near, far)


def _interval(box, camera_x):
    if box is None:
        return None
    left, right, near, far = box
    a, b = left - camera_x, right - camera_x
    lo = max(0.5, 640.0 + _FOCAL * min(a / near, a / far))
    hi = min(1279.5, 640.0 + _FOCAL * max(b / near, b / far))
    return (lo, hi) if lo <= hi else None


def _visible(rows, camera_x, pixels):
    for wall, actors in rows:
        wi = _interval(wall, camera_x)
        for actor in actors:
            ai = _interval(actor, camera_x)
            if ai is None:
                continue
            lo, hi = ai
            if pixels == 0:
                if wi is None or lo < wi[0] - 1e-10 or hi > wi[1] + 1e-10:
                    return True
                continue
            first = math.ceil(lo - 0.5 - 1e-9)
            last = math.floor(hi - 0.5 + 1e-9)
            if first > last:
                continue
            if wi is None:
                if last - first + 1 >= pixels:
                    return True
                continue
            wf = math.ceil(wi[0] - 0.5 - 1e-9)
            wl = math.floor(wi[1] - 0.5 + 1e-9)
            if wf > wl:
                if last - first + 1 >= pixels:
                    return True
            elif (min(last, wf - 1) - first + 1 >= pixels or
                  last - max(first, wl + 1) + 1 >= pixels):
                return True
    return False


def _threshold(rows, start, end, direction, pixels):
    if _visible(rows, direction * start, pixels):
        return start
    if not _visible(rows, direction * end, pixels):
        return end
    low, high = start, end
    for _ in range(42):
        middle = (low + high) * 0.5
        if _visible(rows, direction * middle, pixels):
            high = middle
        else:
            low = middle
    return high


def _fit(values, lower, upper):
    # Dykstra projections solve the small convex trajectory problem. Each
    # constraint touches at most three integral-frame camera positions.
    constraints = []
    for i in range(144):
        constraints.append(((i,), (1.0,), upper[i], 1.0))
        constraints.append(((i,), (-1.0,), -lower[i], 1.0))
    for i in range(1, 144):
        constraints.append(((i - 1, i), (1.0, -1.0), 0.0, 2.0))
        constraints.append(((i - 1, i), (-1.0, 1.0), 0.119999, 2.0))
    for i in range(1, 143):
        constraints.append(((i - 1, i, i + 1), (1.0, -2.0, 1.0), 0.014999, 6.0))
        constraints.append(((i - 1, i, i + 1), (-1.0, 2.0, -1.0), 0.014999, 6.0))
    corrections = [0.0] * len(constraints)
    for iteration in range(18000):
        largest = 0.0
        for k, (indices, coefficients, bound, norm) in enumerate(constraints):
            residual = -bound
            for i, coefficient in zip(indices, coefficients):
                residual += values[i] * coefficient
            previous = corrections[k]
            current = max(0.0, previous + residual / norm)
            delta = previous - current
            if delta:
                for i, coefficient in zip(indices, coefficients):
                    values[i] += delta * coefficient
            corrections[k] = current
            largest = max(largest, abs(delta))
        if largest < 1e-11:
            break
    return values


def animate(scene, layout, name):
    direction = 1.0 if layout['end'] >= layout['start'] else -1.0
    start = direction * float(layout['start'])
    end = direction * float(layout['end'])
    target = int(layout['F']) + (24 if name == 'B' else 0)
    lower, upper = [start] * 144, [end] * 144
    crossing = start
    for frame in range(144):
        z = 8.0 - 2.0 * frame / 143.0
        rows = []
        for row in range(_H):
            slope = (360.0 - row - 0.5) / _FOCAL
            actors = [_row_box(box, z, slope) for box in layout['actor']]
            actors = [box for box in actors if box is not None]
            if actors:
                rows.append((_row_box(layout['wall'], z, slope), actors))
        if frame < target:
            edge = _threshold(rows, start, end, direction, 0)
            upper[frame] = max(start, edge - 1e-6)
        else:
            edge = _threshold(rows, start, end, direction, 2)
            lower[frame] = min(end, edge + 1e-6)
            if frame == target:
                crossing = lower[frame]
    lower[0] = upper[0] = start
    lower[143] = upper[143] = end
    left_time, right_time = float(target), float(143 - target)
    left_distance, right_distance = crossing - start, end - crossing
    speed = 0.8 * min(3.0 * left_distance / left_time,
                      3.0 * right_distance / right_time)
    values = []
    for frame in range(144):
        if frame <= target:
            t = frame / left_time
            value = start + left_distance * (3.0 * t * t - 2.0 * t ** 3)
            value += speed * left_time * (t ** 3 - t * t)
        else:
            t = (frame - target) / right_time
            value = crossing + right_distance * (3.0 * t * t - 2.0 * t ** 3)
            value += speed * right_time * (t ** 3 - 2.0 * t * t + t)
        values.append(value)
    values = _fit(values, lower, upper)
    values[0], values[-1] = start, end
    camera = scene.camera
    for frame, value in enumerate(values):
        camera.location.x = direction * value
        camera.keyframe_insert(data_path='location', index=0, frame=frame)
