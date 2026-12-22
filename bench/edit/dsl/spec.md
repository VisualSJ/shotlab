Write edits.sl in this directory. Blocks begin "take ID" cloning original shot's scene and first camera pose, ignoring subsequent motion. Default camera except S01 and B09 which already have desired base, C01 already has specified opening, F02 and M03 where yaw is absolute. Commands one per line following take, numbers only.
shift dx dy dz (static offset eye+aim)
orbit degrees (total signed Y rotation of eye around aim)
compose x (absolute screen x fraction from left, yaw only, subject at 0 1 0)
pan start end (absolute yaw degrees)
truck start end (x offsets)
dolly z (final eye z)
locksize (zoom proportional to distance to aim)
zoom factor (final focal ratio)
roll start end (absolute degrees)
smooth
range first last (frame numbers; hold outside)

Available as of second pass: world_x start end (absolute eye X, move aim by same displacement, mutually exclusive with truck).
