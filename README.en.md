<div align="center">

<img src="docs/assets/shotlab.svg" alt="" width="72" height="72">

# Shotlab

**A headless 3D blocking and camera engine for creators and AI agents**

Stage a scene, try a camera move, and choose the frame when a character comes into view.

[![CI](https://github.com/itharbors/shotlab/actions/workflows/ci.yml/badge.svg)](https://github.com/itharbors/shotlab/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-347e78)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab)](#quick-start)
[![Rust](https://img.shields.io/badge/Rust-stable-b85c35)](renderer/README.md)

[Quick start](#quick-start) · [Shot examples](bench/dsl/shots.sl) · [Design docs (中文)](docs/README.md) · [Benchmarks](#blender-comparison) · [简体中文](README.md)

</div>

![Two takes of the same corridor shot. The second character appears at three seconds on the left and four seconds on the right.](docs/assets/reveal.gif)

## “Reveal the person behind the wall one second later.”

Keep the set, blocking and lens fixed. Only the timing of the camera’s lateral move changes.

In this [six-second shot](bench/holdout/dsl/program.sl) at 24 fps, the second character first appears on frame 72. One line delays the reveal by a second.

```diff
-reveal actor wall $F
+reveal actor wall $F+24
```

Shotlab computes a camera path from the wall edge and the character’s silhouette. Keep `expose 0.5 8` on the next line to reveal half the silhouette eight frames later in both takes.

## Quick start

Install Python 3.10+, stable Rust and the zlib development files. Use Xcode Command Line Tools on macOS or `zlib1g-dev` on Debian or Ubuntu. The demo runs on the CPU without Blender or an API key.

From the repository root, render both takes shown above.

```sh
cargo build --release --locked --manifest-path renderer/Cargo.toml
python3 shotlab.py bench/holdout/dsl/program.sl out/demo \
  --stage bench/holdout/example.json --frames 144 --hd \
  --style bench/readability/dsl/final.sl
```

Compare `out/demo/A_88.png` with `out/demo/B_88.png`. The second character is visible only in take A.

| What to change | Where to edit |
| --- | --- |
| Wall position, character dimensions and movement | [Stage · JSON](bench/holdout/example.json) |
| Camera position, move duration and reveal timing | [Takes · DSL](bench/holdout/dsl/program.sl) |
| Tone of each figure and body part | [Style · DSL](bench/readability/dsl/final.sl) |

Each frame produces an RGB image and an object ID mask (`.id.png`). The initial geometry and camera samples are in `meta.json`. The default resolution is 480 × 270. Use `--hd` for 1280 × 720.

<details>
<summary>Encode take A with FFmpeg</summary>

```sh
ffmpeg -framerate 24 -i out/demo/A_%02d.png -c:v libx264 -pix_fmt yuv420p out/demo/A.mp4
```

</details>

## Blender comparison

Two agents worked from the same brief. One used Shotlab’s DSL and the other used Blender’s Python API directly.

| Trial | Shotlab | Blender |
| --- | ---: | ---: |
| [Corridor timing](report/holdout/summary.json) · layouts passing all checks | 12 / 12 | 12 / 12 |
| [Same trial](report/holdout/agents.json) · agent output tokens | 324 | 2,348 |
| [Ten-shot replay](report/readability/replay-time.json) · median process time for 240 frames | 0.38 s | 3.22 s |

Authoring counts come from one paired trial and exclude engine development. Replay times cover five runs at 480 × 270 on an Apple M3 Pro. Rendering settings and parallelism differ. [Explore all five experiments, including failures and reproduction steps (中文) →](docs/README.md#评测与实验)

**Version 0.5 is a CLI prototype.** Python evaluates the shots and Rust renders on the CPU. Geometry consists of axis-aligned boxes. The reveal solver assumes a single tall wall, a stationary subject and a level camera facing −Z.

## Contributing

[Request a feature](https://github.com/itharbors/shotlab/issues/new?template=feature.yml) · [Report a bug](https://github.com/itharbors/shotlab/issues/new?template=bug.yml) · [Evaluation roadmap](eval/outline.md)

<details>
<summary>Run CI checks locally</summary>

```sh
cargo fmt --manifest-path renderer/Cargo.toml -- --check
cargo test --locked --manifest-path renderer/Cargo.toml
cargo build --release --locked --manifest-path renderer/Cargo.toml
python3 -m unittest discover -v
python3 scripts/coverage.py
git diff --exit-code -- eval/coverage.md
```

</details>

[Apache License 2.0](LICENSE) · External works and third-party software retain their respective licenses.
