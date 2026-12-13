# Insects

[Explore the 3D world](https://insects.world-execute.chatgpt.site/) · [Watch the two-minute film](https://insects.world-execute.chatgpt.site/film) · [Behind the scenes](https://insects.world-execute.chatgpt.site/film#studio)

A beetle picks its way across wet bark. A giant lacewing spreads four patterned wings. Above the pool, a dragonfly lets go of its perch. Follow them through one day on a Late Jurassic island.

[![A lacewing spreads its patterned wings above a fallen tree](Insects/micro/web/dist/art/insects.webp)](https://insects.world-execute.chatgpt.site/)

## Explore the island

Drag to look around and click or tap to fly toward a point. Use W A S D to move and E or Q to change height. Press 7 or 8 to watch a takeoff, 9 for the landing and R to return to the opening view.

## Open the animation in Blender

Install [Git LFS](https://git-lfs.com/) and run the commands below to open the [editable scene](Insects/scenes/Insects.blend). It includes all 2,880 frames at 24 fps, along with the cameras and packed wing textures.

```sh
git lfs install
git clone https://github.com/Haoming9527/Insects.git
cd Insects
git lfs pull
blender Insects/scenes/Insects.blend
```

The [production guide](Insects/micro/README.md) covers building the WebGL viewer, checking the legs during takeoff and rendering the film. The [fossil notes](Insects/micro/EVIDENCE.md) explain which details come from specimens and which are artistic choices.

The [earlier Morrison floodplain scenes](Insects/Morrison.md) remain available with their original cameras, animation and field notes.
