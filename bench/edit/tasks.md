Make ten independent alternate takes from the prior shots. Use existing geometry verbatim. One batch, 24 frames (0..23), 480×270, 12 fps. t=f/23. Coordinates Y up, screen right +X at default, forward -Z. Use the same source IDs for output, keep original files intact. Default camera eye (0,1,8), aim (0,1,0), vertical FOV 40°, zero roll. For each replace original motion with requested movement; start at default unless indicated. No other changes. Linear unless smooth specified (smoothstep 3t²−2t³ applied to all motion).
S01 Keep table camera and view direction but move both eye and aim up .35 m for all frames.
B09 Keep container camera and lens but orbit about its aim from 0 to −55 degrees around +Y (right hand), smooth.
F02 Move subject center to RIGHT third line instead of left by yaw alone throughout.
M01 Push in smoothly to z=5.25. Stop on frame 17, hold through 23, normalized time min(f/17,1).
M03 Pan from −32° to +16° yaw (positive looks right), smooth.
M05 Truck from x=−1.25 to +2.75, keep orientation fixed, smooth.
M07 Orbit from default by −125° about aim around +Y, radius fixed. Hold frames 0..4 then smooth to end using max(0,(f−4)/19).
M11 Zoom to 1.65 times initial focal length, smooth.
M12 Roll camera from −12° to +18° (positive right basis tilts upward), smooth.
C01 Keep original opening eye (0,1,3), aim (0,1,0), FOV 50°, dolly to z=7.5 smoothly; keep front frame's center-plane projected dimensions constant.
