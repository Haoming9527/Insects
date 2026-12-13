# Beneath the Fronds

A beetle negotiates wet bark, a lacewing opens four patterned wings and a dragonfly leaves its perch. The set is a small pool on an imagined Late Jurassic island near present-day southern Germany. [Evidence and interpretation](EVIDENCE.md) explains the change of locality.

## In Blender

Open [Beneath_the_Fronds.blend](../scenes/Beneath_the_Fronds.blend) after running `git lfs pull`. The file contains the animation, the cameras, three packed wing textures and the daylight preview materials. One scene unit represents 1 mm. The objects form parented articulated chains. The Dope Sheet contains ordinary animation curves, so the file opens with script execution disabled. Use Numpad 0 for the camera and Home in the Timeline to see all 2,880 frames.

| Frame | Detail |
| --- | --- |
| 75 | The focal plane passes from a drop to the beetle. |
| 364 | An Archaeopteryx crosses above the stems. |
| 468 | The nearer claws contact the log. |
| 786 | The lacewing opens its wings. |
| 1,392 | The dragonfly turns its head. |
| 1,839 | The legs approach the twig at the end of the flight. |
| 2,290 | Light passes through the wings at dusk. |

## Fly the camera

The exported set and its materials are included. Use a WebGL 2 browser with hardware acceleration.

```sh
cd jurassic-earth/micro/web
npm ci
npm run build
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

Open [the local scene](http://127.0.0.1:8080/). Drag to turn. Click or tap to move toward a point. Fly with W A S D and use E and Q to rise or descend. Hold Shift for speed. On a phone, drag the lower left to move and the right to turn. Use the wheel or pinch to zoom. R returns to the first view. M toggles sound. Keys 1–6 jump to the lacewing, beetle, dragonfly, pool, storm and clearing. Interacting starts the moving clock.

## Rebuild the animation

Run from `jurassic-earth`. Blender 4.0.2 with Python 3.12 was used on Linux. The interpreter running Blender needs NumPy and SciPy. The original setup loads them from `.deps`. A Blender distribution with a different Python ABI needs matching packages in its own interpreter.

```sh
python3 -m pip install --target .deps numpy scipy opencv-python-headless moderngl glcontext
export PYTHONPATH="$PWD/.deps"
python3 micro/weave.py
blender -b --factory-startup --python-exit-code 1 -P micro/build.py
python3 micro/projector.py renders/proof --width 1280 --frames 75,364,786,1392,2290 --aa 2
```

The generator writes a new master under `blender/Insects` and overwrites the derived world bundle in `micro/web/dist/world`. Make a copy of edits before rebuilding. To prepare a self-contained public copy run `python3 micro/portable.py` with zstd installed.

The feature uses a separate OpenGL 4.1 renderer with a headless EGL context. The film and the web viewer share the materials in `web/shaders`. Blender's native preview differs in lighting, motion of airborne spores, water, wing transmission, rain and depth of field. Film regeneration uses the authoring code and its exported animation. Changes made only in the Blender UI stay in the file.

To print the 12 silent 4K reels, use `python3 micro/film.py --shoot`. The default is FFmpeg with NVIDIA H.264 hardware encoding. For libx264 set `SOFTWARE_ENCODER=1`. Existing complete reels are reused. Move `renders/Insects4K` aside for a new edit. The public repository contains the 3D work and an ambient sound loop. The stereo mix, composer source, technical film and hosting configuration are separate.
