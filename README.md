# Four Seasons in Huizhou · 四季徽州

A year in southern Anhui, told in one minute. The camera starts above a sea of cloud, drops to a spoonful of tea, follows rain off a roof and reaches a paper fish glowing in the snow.

This is the refined cut of the original 24-shot film. It combines 18 AI-generated stills projected onto meshes with six licensed live-action inserts, procedural weather, animated light and a score composed in Python. The landscapes are artistic interpretations. This is a linear film with a programmable renderer.

## Screen the film

Open [the player](site/index.html) in a browser after downloading the project. The player lets you jump between four seasons. Turn on English subtitles for the title translations. See the [production prompt](PROMPT.md) and [credits](CREDITS.md).

Use GitHub Pages with GitHub Actions as its source. Run the Publish film workflow on main. It deploys only the site directory and the two public notes. A renderer rebuild does not replace the screening copy automatically.

## Render a first shot

Use 64-bit Python 3.11, a graphics driver that exposes desktop OpenGL 4.3 and FFmpeg with libx264 and AAC on PATH. Run these commands inside this directory, preferably in a virtual environment.

```sh
python -m pip install -r requirements.txt
python -B render.py proof
python -B render.py demo
```

Open `output/proof.jpg` for the contact sheet. Dark tiles identify external clips you have yet to supply. The demo renders all 57 frames of the fish lantern shot, including the corresponding music, to `output/demo-540p.mp4`. Both commands work offline after setup. A remote session without hardware OpenGL support may fail to create a context.

## Render the full film

1. Follow the six [source links](CREDITS.md). Supply your own authorized MP4 copies in `stock/` under the listed filenames. The original source hashes, in-points and frame steps are in [shots.json](shots.json). A different frame rate or trim will change the edit.
2. Run `python -B render.py proof` and check the framing of all 24 shots.
3. Run `python -B render.py film` for 1920 × 1080, or `python -B render.py film --width 3840` for 3840 × 2160. The film command stops on missing clips. The MP4 runs for 60 seconds at 24 fps with stereo audio.

Set `HUIZHOU_STOCK` to use a different footage folder and `HUIZHOU_OUTPUT` to redirect renders. Repeated runs replace the same outputs. The portable export uses H.264 and a fresh AAC encode of the included lossless mix. The screening master used 10-bit HEVC, so its file hash will differ.

## Explore the craft

- [PROMPT.md](PROMPT.md) is a self-contained production brief. [plates.json](plates.json) holds the 18 individual image prompts, keyed by filename stem.
- [timeline.py](timeline.py) sets shot boundaries, titles, camera endpoints and atmosphere. [render.py](render.py) applies the refined lens moves, samples moving elements within the shutter interval and exports frames. Integers 21–26 designate footage assets, distinct from edit order.
- [cinema.py](cinema.py) builds the mesh, the silhouette of the paper fish and the title textures. The GLSL programs shape the valley, animate the lantern and weather, then composite type and grain.
- The PNGs, inverse-depth arrays, fonts and lossless mix are ready to render. To experiment with a replacement image, keep the same stem and provide a corresponding float32 depth map. Optional [relief.py](relief.py) creates missing maps with `onnxruntime` and your own compatible `depth.onnx` accepting normalized RGB in 1 × 3 × 504 × 896 format. Model weights are excluded.
- For the optional music rebuild, save the files linked by [score/sources.json](score/sources.json) using their manifest keys in `score/samples/` for instruments and `score/ambience/` for field recordings. Run `python -B score/score.py`. It writes score, ambience and mix WAVs under `score/rebuild/`. The renderer reads `assets/music.flac`.
