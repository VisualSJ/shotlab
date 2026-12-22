# Shotlab native renderer

Build with `cargo build --release --manifest-path renderer/Cargo.toml`.
Run `renderer/target/release/shotlab-renderer input.txt outdir`.
Append `--hd` for native 1280×720 RGB and ID PNGs with the same camera FOV.
HD uses one sample per pixel and caps parallel buffers at four workers to keep
memory bounded; default 480×270 output retains 2× supersampling and eight workers.
Requires Rust and system zlib (included with macOS); there are no Cargo dependencies.

Input contains whitespace-separated records, one record per line:

```
frame example 6 4 7 0 1 0 45 0
box 1 0 1 0 2 2 2
box 2 2.5 0.5 0 1 1 1
end
```

Frame fields are name, eye XYZ, target XYZ, vertical FOV degrees, roll degrees.
Box fields are ID (1–254), center XYZ and positive size XYZ. Repeat frame/end blocks.
Blank lines and `#` comments are accepted. Names must be unique and cannot contain
path separators. Coordinates are right handed, Y up. Positive roll moves the camera's
right basis toward its up basis.

Each frame writes an RGB `NAME.png` and an 8-bit grayscale `NAME.id.png`.
The latter contains exact box IDs, with background and implicit floor zero. Explicit ground boxes keep their IDs. Default RGB uses 2×
supersampling; the ID mask uses one nearest sample per pixel. Boxes have warm matte
white faces with directional shading and cast shadows onto each other and the slate
floor. Soft contact shadows ground the boxes. The floor is at the lesser of zero
and the lowest box bottom. A thin slab containing the other boxes beneath the scene
replaces the implicit floor, so its perimeter meets the background directly. Compact
soft contact shading applies to box tops as well as the implicit floor. Very subtle
half-pixel RGB seams distinguish adjacent box IDs without changing the ID mask. Near clipping is 0.025 world units. Frames render in up
to eight parallel threads, with bounded per-thread buffers.

`cargo test --manifest-path renderer/Cargo.toml` checks camera convention, clipping,
input validation, explicit-ground recognition and receiver-height contact shading.

Optional per-box neutral tones append two numbers to the box record:
`box ID cx cy cz sx sy sz FRONT SIDE`. The Rust renderer accepts finite values
35 ≤ SIDE < FRONT ≤ 255. SIDE is the unlit reference; FRONT is the +Z plane
without cast shadows. Contacts, shadows and geometry still apply. With no
tone fields, the existing warm white material remains unchanged.
