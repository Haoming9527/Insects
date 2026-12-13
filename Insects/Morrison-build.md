# Building and rendering EARTH

Use this directory as the working directory for all commands. On Linux, run `python3 tools/prepare.py` once after `git lfs pull`. The two scenes in `scenes/` are distribution copies. The preparation command leaves existing files in `blender/` alone. It also creates the scratch directories used below.

## Render one frame

The production used Blender 4.0.2 for authoring and a headless Blender 5.2.0 LTS build for Cycles. The batch tools use Python 3.11+ both inside and outside the renderer. Set `BLENDER_RENDERER` to your rendering executable if it differs from the `blender` on your path.

```sh
export GPU=CPU
python3 tools/queue_render.py --profile animatic --only 829 --folder renders/preview
```

Open `renders/preview/Earth_0829.png`. Logs are in `logs/animatic.txt`. For compatible NVIDIA hardware set `GPU=OPTIX`. The worker leaves a 40 GB free-space reserve. If you only want a still, use F12 in Blender. The scene renders there without the worker or its output checks.

## Rebuild the world

Work in a separate copy for a rebuild. Authoring regenerates the working scenes and several cache files. The production authoring build uses **Python 3.12** on Ubuntu 24.04. Use wheels matching Blender’s Python ABI. The authoring modules load `.deps` on 3.12. Other builds can set `PYTHONPATH` and pass `--python-use-system-env` with matching dependencies.

```sh
python3.12 -m pip install --target .deps numpy==1.26.4 scipy==1.13.1 scikit-image==0.24.0
mkdir -p caches checkpoints blender logs
export OPENBLAS_NUM_THREADS=2
blender -b --factory-startup --python-exit-code 1 -P build.py
blender -b --factory-startup checkpoints/05_Floodplain.blend --python-exit-code 1 -P assemble.py -- --master
blender -b --factory-startup --python-exit-code 1 -P breakdown.py
```

1. [Anatomical profiles](animals/profiles.py) describe soft-tissue envelopes in metres. [Surface construction](animals/surface.py) samples volumes, extracts triangle meshes and smooths them. Geometry cache keys include the source, profile and sampling scale.
2. [Behaviour](simulation/behaviour.py) integrates bounded speeds and physiological state on directed routes. [Locomotion](animals/locomotion.py) places feet, solves limb chains and bakes the poses. The animal caches record state, head trajectories and contacts.
3. [Terrain](world/land.py) and [water](world/water.py) use a shared [channel model](world/hydrology.py). [Plant placement](world/trees.py) distributes stands. [Interactions](simulation/interaction.py) place local splashes and wet soil around contacts. The erosion and vertebra caches can be moved aside in a rebuild copy to force regeneration.
4. [Photography](cinematography/track.py) binds the final cameras. [Master assembly](master.py) adds the cover cameras and the in-file guide. [Breakdown](breakdown.py) reuses the lead rig and route caches.

Rebuilding can change floating-point results, Blender file hashes and procedural details across versions. To reproduce the saved edit, use the distributed scenes. Their internal file browser bookmark has been cleared. The [inventory](scenes/inventory.json) was measured on that portable master.

## Batch rendering and finishing

```sh
python3 tools/full_print.py --profile animatic
python3 tools/full_print.py --profile final
python3 tools/companions.py covers studio passes
```

The first two commands can take `--start` and `--end` or `--dry-run`. The final job writes 3,840 × 2,160 half-float linear EXRs. The frame journal records the camera, lens, render settings, elapsed time, size and source hash. Rerun after interruption to resume. A file named `STOP` in the output directory stops the worker between frames. Move it aside to resume. Plan for hundreds of gigabytes if keeping all intermediates.

[Render settings](config/renders.json) define separate profiles. The diagnostic job makes a multilayer EXR at one selected frame per camera, with motion blur disabled to preserve the vector pass. The film uses motion-blurred beauty renders. The three still cameras and their frame numbers are in [covers.json](config/covers.json).

For grading, use a Python environment with NumPy, OpenImageIO and PyOpenColorIO, such as the Python shipped with the production renderer. Point `BLENDER_OCIO` at that Blender installation’s `datafiles/colormanagement/config.ocio`. These examples assume its Python executable is in `GRADE_PYTHON`.

```sh
"$GRADE_PYTHON" compose.py
"$GRADE_PYTHON" compose.py --source renders/cover --out covers --proxy previews/coverproof --partial --clean
```

[Colour settings](config/colour.json) drive the AgX finish. Each picture uses its own time sample. The [title masks](caches/titles) are already included. To regenerate type or assemble the companion, install the packages in [requirements.txt](requirements.txt) into a Python 3.12 environment. Pycairo needs Cairo headers to build. Install the URW Base 35 OpenType fonts and set `TYPE_DIRECTORY` if the fonts are outside the standard Linux location.

```sh
python3 cinematography/lettering.py
OPENCV_IO_ENABLE_OPENEXR=1 python3 tools/cut_lab.py
```

The short combines 540 studio frames with 180 film inserts in `renders/labprint`. Blocks 9, 11 and 12 require the main plates. The final comparison uses the same instant in the raw and graded image.

## Check the result

```sh
blender -b --factory-startup blender/Jurassic_Earth_Master.blend --python-exit-code 1 -P tools/inventory.py
blender -b --factory-startup --python-exit-code 1 -P tools/mechanics.py
blender -b --factory-startup --python-exit-code 1 -P tools/contact_macro.py
python3 tools/filmcheck.py renders/review --output previews/review --strips 1
```

The audits write to `documentation/`, `logs/` and `previews/`. The evaluated polygon counts expand repeated vegetation across the scene. They are distinct from the number of camera-visible faces. The control audit measures planted feet during stance. The water, mud, tissue deformation and herd motion are procedural approximations. A full fluid solver, tissue mechanics and a free-ranging ecological simulation would make different predictions.
