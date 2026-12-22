Create one file shots.sl. ASCII whitespace separated. One command per line. Coordinates in task convention. Numeric literals only, no expressions. Commands:
scene NAME     (starts a new empty scene; ends previous block)
box NAME cx cy cz sx sy sz
shot TASK_ID SCENE_NAME    (starts a new shot referencing an existing scene)
key FRAME eyeX eyeY eyeZ aimX aimY aimZ verticalFovDegrees rollDegrees
orbit 180   (optional after keys: rotate camera position about aim, right-handed around world Y by angle*t)
Each shot needs at least one key. Keyframes interpolate eye, aim, cot(vfov/2), roll linearly, holding endpoints. Use keys per frame if needed. No inline comments. No implicit geometry or camera.
