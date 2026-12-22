Ten independent tasks. World Y up, meters, viewer at +Z facing -Z. Right handed. 480×270 square pixels. 24 frames numbered 0..23 at 12fps inclusive endpoints, t=f/23. All moves linear in t unless specified. White axis aligned boxes only. Every task except S01 and B09 uses this common plaza:
box center XYZ then full size XYZ:
ground 0 -.1 0 20 .2 20
subject 0 1 0 1 2 1
left -3 1.5 -4 1 3 1
right 3 1 -4 1 2 1
back 0 .4 -6 10 .8 .4
Default camera eye (0,1,8), look at (0,1,0), roll 0, vertical FOV 40 degrees. No decorations. Use exact English object names. Do not add boxes beyond spec.
S01 table: only ground as above, table top 'top' centered (0,1,0) size (2,.1,1.2), 4 legs named leg1..4 at x=±.85,z=±.45, width and depth .1 from floor to bottom of top. 'cup' .16×.24×.16 standing on top with center .15 from right and front edges (+x,+z). Eye (3,3,4), target (0,.8,0).
B09 containers: only ground and six boxes named crate1..6 each (1.9,1,2), three stacks on floor, x=-2,0,2 with heights 1,2,3 respectively at z=0; eye (5,4,9) target (0,1.3,0).
F02 place subject center on left third line at mid height via yaw only, eye fixed.
M01 dolly from default to z=4, constant optics.
M03 pan from yaw -20° to +20° (positive looks right), no tilt.
M05 truck x=-2 to 2, keep orientation fixed.
M07 horizontal 180° orbit about subject center, start default, pass +X side, constant radius and lock target.
M11 zoom in place, linearly double focal length at fixed sensor.
M12 roll from 0 to 25° CCW (camera right vector turns toward world up).
C01 dolly zoom: for this variant only replace subject with open frame of four bars at z=0, outer square 2m centered at (0,1,0), bar width and depth .1; vertical bars full height, horizontal bars fit between them. names L R T B. replace back by sign centered (0,1,-6), size (2,2,.1) named sign. Keep ground, left and right. Eye z=3 to 6 and vertical FOV initially 50°. Keep frame's projected center-plane dimensions constant by increasing focal length.
