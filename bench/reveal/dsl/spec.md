Write program.sl using native take commands, one block per take. Locked scene exposes shot base, named object wall, named group actor and numeric parameters $start $end $F. Each block begins "take NAME base" (NAME A or B). Syntax one command per line:
world_x FROM TO (absolute eye x track; linear entire shot by default)
ease FRAMES (smoothstep transition over this many frames with hold before/after; centered in shot by default)
reveal GROUP OCCLUDER FRAME (shift ease window to first silhouette appearance around box edge; requires ease and world_x, locked moving z kept)
FRAME can be a number or $parameter with optional signed integer addition without spaces. Other numeric operands can also reference parameters. No need to define geometry or initial camera.
