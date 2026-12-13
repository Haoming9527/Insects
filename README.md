# Jurassic

## Beneath the Fronds

An insect-scale film and a free-moving 3D world. Watch a beetle pick its way across a log, fly past a giant lacewing and find a dragonfly over the pool. A single feathered Archaeopteryx crosses the clearing.

![The patterned wings of a Jurassic lacewing above a fallen tree](jurassic-earth/micro/web/dist/art/fronds.webp)

Open the [editable Blender set](jurassic-earth/scenes/Beneath_the_Fronds.blend) with Git LFS. The [interactive source and controls](jurassic-earth/micro/README.md) include the browser viewer and a renderer for the same animated geometry. Read [the fossil notes](jurassic-earth/micro/EVIDENCE.md) for the evidence behind the island setting and the limits of the reconstruction.

## Earlier production · Morrison floodplain

**EARTH · 150 million years ago** follows a herd of *Diplodocus* across a reconstructed Morrison floodplain. A beetle crosses a fern, a stegosaur feeds at the forest edge, and an *Allosaurus* watches the river from cover.

![Sauropods wading through sunlit water at the ford](jurassic-earth/scenes/The_crossing.jpg)

### Open the scenes

The [editable master](jurassic-earth/scenes/Jurassic_Earth_Master.blend) holds 2,880 frames at 24 fps. The [studio companion](jurassic-earth/scenes/Anatomy_of_the_Film.blend) contains the 3D demonstrations for a 30-second breakdown. The scenes use embedded animation and procedural materials. They open without add-ons or automatic script execution.

Install [Git LFS](https://git-lfs.com/) before cloning. The Blender files and detailed body meshes use LFS. A small text file beginning with `version https://git-lfs.github.com` is a pointer.

```sh
git lfs install
git clone https://github.com/Haoming9527/Jurassic.git
cd Jurassic
git lfs pull
cd jurassic-earth
python3 tools/prepare.py
blender blender/Jurassic_Earth_Master.blend
```

Use Python 3.11 or newer for the preparation script. It verifies the [scene hashes](jurassic-earth/scenes/SHA256SUMS) and [cache index](jurassic-earth/documentation/cache_index.json) and makes working copies without overwriting edits. To browse the scenes directly, open either file in `jurassic-earth/scenes` with Blender 4.0.2 or newer.

### Explore the master

The saved view opens at frame 829. Scrub through the markers to switch cameras. Use Numpad 0 to toggle the camera view, and turn on overlays for the rigs. Blender’s Text Editor contains a guide to the controls, edit and three cover cameras. Far canopy instances are disabled in the viewport for interactive work.

| Frames | What to inspect |
| --- | --- |
| 433–552 | The beetle’s six legs reach for the moving fern surface. |
| 553–1,032 | A single camera climbs from a footfall to the head of the lead animal. |
| 2,095 | Raindrops collect on the orbital ridges of the theropod. |
| 2,374 | Four long-necked animals cross the ford as the sun falls. |

The [camera map](jurassic-earth/caches/edit_map.json) lists all 22 intervals. The [scene inventory](jurassic-earth/scenes/inventory.json) separates 423 mesh datablocks from instanced geometry. Seven dinosaur armatures share 741 bones across four genera. The [movement audit](jurassic-earth/documentation/mechanics.json) measures foot controls during stance. Skin and soil can deform independently of those controls.

### Reproduce the pictures

Follow [Building and rendering](jurassic-earth/README.md) for a quick CPU preview, the two Blender authoring stages, batch rendering, grading and the studio cut. This repository covers the 3D production. The finished movie, music sessions and private screening site are separate.

### Read the field notes

The [animal notes](jurassic-earth/research/animals.md) and [habitat notes](jurassic-earth/research/habitat.md) distinguish fossil measurements from comparative anatomy and artistic choices. Colour, individual interactions and the timing of the weather are interpretations. The 4 × 4 km valley brings several Morrison environments together in one imagined place.
