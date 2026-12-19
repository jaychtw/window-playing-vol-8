# Window Playing · Vol. VIII

Mechagodzilla is in the house!

A single-figure inspection and posing sandbox based on the supplied photographs of the 1993 Mechagodzilla collectible and six head close-ups. The base machine flies without the Garuda pack.

[Download the self-contained game](https://raw.githubusercontent.com/jaychtw/window-playing-vol-8/main/Window-Playing-VIII.html) or [inspect the Blender project](studio/Mechagodzilla.blend). Save the HTML file and open it in a modern browser with WebGL and gzip DecompressionStream support. No install or network connection is needed after download.

![Mechagodzilla in flight, Blender render](previews/flight.jpg)

[Standing figure](previews/standing.jpg) · [Head detail](previews/head.jpg) · [Front](previews/front.jpg) · [Profile](previews/profile.jpg) · [Crown](previews/crown.jpg) · [Plasma hatch](previews/hatch.jpg)

## Play

- **Actions** offers Flight, Mega Buster, Twin lasers, Plasma Grenade, Shock anchors and Roar. Pause any sequence to inspect it. Switch to Pose and move a joint to take over. Reset pose returns the figure to its resting stance.
- **Pose** lets you drag a marker or the armor itself, even with markers hidden. For finer control, use the joint selector and sliders. Drag down on the lower jaw to open it. Select Torso for the plasma hatch. Copy one limb's settings to its partner.
- **Lights** controls the eyes, dorsal plates, plasma port and thrusters. Open the hatch to see the port. Action effects can temporarily illuminate a zone. Sound starts muted.
- Drag the background to orbit. Pan with the hand tool, Shift-drag, right drag or two fingers. Scroll or pinch to zoom. With the canvas focused, use the arrows, +/− and Home. The camera saves a PNG without the controls.
- Use 繁中 for Traditional Chinese. 支援繁體中文、觸控操作、關節拖曳及動作暫停。

## Studio

The Blender 5.3 project contains a 48-bone rigid armature. The marked timeline holds the six mechanical sequences. Beam, glow, cable and synthesized sound effects run in the browser. For manual posing in Blender, use Pose Mode with overlays enabled. Unlink the action first to avoid timeline playback resetting your pose.

The seven tail links move together. Joint limits are individual, so extreme combined poses may overlap armor. Dimensions and the split shutter motion are visual interpretations of the supplied photos. This is an independent fan project.

Serve this directory to develop using the modular index page. To regenerate everything in a working copy, run these commands from the repository root with Blender 5.3, Python 3 and Node 22 or newer. The first command regenerates the Blender file, so preserve any hand edits first.

```sh
blender -b --python-exit-code 1 -P studio/build.py
blender -b studio/Mechagodzilla.blend --python-exit-code 1 -P studio/export.py
python3 studio/standalone.py
node tests/rig.cjs poses.json
blender -b studio/Mechagodzilla.blend --python-exit-code 1 -P studio/motion.py -- poses.json
blender -b studio/Mechagodzilla.blend --python-exit-code 1 -P studio/render.py
```

Run `node tests/rig.cjs` without arguments to test the offline bundle. It uses Three.js for mesh picking, transforms and projection with simulated input and stubbed DOM and GPU surfaces. It does not test WebGL pixel output.

The action choreography draws on [Wikizilla's Heisei Mechagodzilla profile](https://wikizilla.org/wiki/Mechagodzilla_(Heisei)#Abilities). Three.js r128 is included under its MIT license in assets/three.min.js. The posing interface and exporter are adapted from Window Playing Vol. VII.
