import math
from previous import _row_box, _interval, _threshold, _fit, _FOCAL, _H


def _counts(rows, camera_x):
    total = visible = 0
    for wall, actors in rows:
        spans = []
        for actor in actors:
            interval = _interval(actor, camera_x)
            if interval is None:
                continue
            lo = math.ceil(interval[0] - .5 - 1e-9)
            hi = math.floor(interval[1] - .5 + 1e-9)
            if lo <= hi:
                spans.append((lo, hi))
        if not spans:
            continue
        spans.sort()
        merged = []
        for lo, hi in spans:
            if merged and lo <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
            else:
                merged.append((lo, hi))
        wi = _interval(wall, camera_x)
        wf, wl = 1, 0
        if wi is not None:
            wf = math.ceil(wi[0] - .5 - 1e-9)
            wl = math.floor(wi[1] - .5 + 1e-9)
        for lo, hi in merged:
            count = hi - lo + 1
            total += count
            visible += count - max(0, min(hi, wl) - max(lo, wf) + 1)
    return visible, total


def _half_edge(rows, start, end, direction):
    low, high = start, end
    for _ in range(33):
        middle = (low + high) * .5
        visible, total = _counts(rows, direction * middle)
        if total and 2 * visible >= total:
            high = middle
        else:
            low = middle
    return high


def _seed(times, positions):
    widths = [times[i + 1] - times[i] for i in range(3)]
    slopes = [(positions[i + 1] - positions[i]) / widths[i] for i in range(3)]
    tangents = [0.0] * 4
    for i in (1, 2):
        a, b = slopes[i - 1], slopes[i]
        if a > 0 and b > 0:
            w1 = 2 * widths[i] + widths[i - 1]
            w2 = widths[i] + 2 * widths[i - 1]
            tangents[i] = (w1 + w2) / (w1 / a + w2 / b)
    values = []
    segment = 0
    for frame in range(144):
        while segment < 2 and frame > times[segment + 1]:
            segment += 1
        h = widths[segment]
        t = (frame - times[segment]) / h
        value = ((2*t**3 - 3*t*t + 1) * positions[segment]
                 + (t**3 - 2*t*t + t) * h * tangents[segment]
                 + (-2*t**3 + 3*t*t) * positions[segment + 1]
                 + (t**3 - t*t) * h * tangents[segment + 1])
        values.append(value)
    return values


def animate(scene, layout, name):
    direction = 1.0 if layout['end'] >= layout['start'] else -1.0
    start = direction * float(layout['start'])
    end = direction * float(layout['end'])
    target = int(layout['F']) + (24 if name == 'B' else 0)
    half_time = target + 8
    lower, upper = [start] * 144, [end] * 144
    first_position = half_position = start
    for frame in range(144):
        z = 8.0 - 2.0 * frame / 143.0
        rows = []
        for row in range(_H):
            slope = (360.0 - row - .5) / _FOCAL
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
                first_position = lower[frame]
            half_edge = _half_edge(rows, start, end, direction)
            if frame < half_time:
                upper[frame] = min(upper[frame], half_edge - 1e-6)
            else:
                lower[frame] = max(lower[frame], half_edge + 1e-6)
            if frame == half_time:
                half_position = lower[frame]
    lower[0] = upper[0] = start
    lower[143] = upper[143] = end
    values = _seed([0, target, half_time, 143],
                   [start, first_position, half_position, end])
    values = _fit(values, lower, upper)
    values[0], values[-1] = start, end
    camera = scene.camera
    for frame, value in enumerate(values):
        camera.location.x = direction * value
        camera.keyframe_insert(data_path='location', index=0, frame=frame)
