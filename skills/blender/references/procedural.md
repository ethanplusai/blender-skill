# Build for the moving lens

Use this approach when the viewer will move through a space, expose hidden surfaces or disturb the set. For a still, go straight to construction and lighting. Keep any approved lens, motion or artwork. For a limited fix, work on the affected segment.

## Prove the encounter

Pick the moment most likely to betray the illusion. For a lens pushing between reeds, the near blade has to sweep across the frame, bend away from the lens, then spring back while the root stays planted. A distant landmark should remain steady enough to read the camera's travel.

Block a short stretch at real scale. Include the ground, one fully shaped obstacle, a middle plane and a distant landmark. Light it from the intended direction. Render through the actual lens at reduced resolution, including the approach, the closest pass and its aftermath. Inspect a second view across the path. If the blade vanishes before the bend, change the staging or show its moving shadow. Review the interaction and its identifying detail separately. A wide view can show the bend while losing the bead of water that gives the blade scale. A tight crop can show the bead while making flex look like sideways travel. If one view cannot carry both, let the approach establish the surface, then keep enough of the anchored silhouette visible to read the release.

## Separate the action from the camera

Spend the next proof on the uncertainty that matters. For a short interaction, use the same few moments in two views.

- **What reaches the viewer?** Start with the intended lens, lighting, shutter and grade. Watch the approach through the recovery once at playback speed with sound off, at the size people will see it. Name the moving part, the moment it acts and the visible response. A beautiful freeze frame can hide an unreadable release. If you have only stills, inspect adjacent poses and leave playback unverified.
- **What happens in space?** Hold a side view still and inspect the evaluated surfaces around the event. Check attachment, the first touch, load, separation and where the energy goes. Sample fractional frames around fast changes. For soft bodies distinguish flattening against the surface from passing through it. A rigid proxy can be wrong once the shape changes.

If the motion checks out but the action disappears, hold the animation fixed. Try one change to the sight line, focus, background contrast or shutter. Keep a visible landmark so tracking the moving part cannot erase its travel. If the action reads but contact fails, preserve the lens and framing. Correct the local pose, deformation or timing, then update dependent cues. When both fail, settle the motion in a simple side view before refining the shot. If both work, keep the take.

For example, a felt hammer can meet a string precisely while its rebound vanishes against the shadows of neighboring strings. Slide the camera until a strip of light opens between felt and wire on release. Compare the same frames and the moving shot. The new angle earns its place if the rebound reads and the felt still looks tactile. Check sound last so a perfectly timed knock cannot supply a missing visual cue.

## Make the performance reusable

- Sample a continuous path against the built ground. Separate support motion (feet, suspension, a dolly) from where the operator looks. Give the gaze a reason to turn, the focus time to catch up and the body time to settle. Preserve the sign continuity of neighboring quaternions when interpolating rotations.
- Use one clock. With `first` set to the scene start, elapsed seconds at frame `f` are `(f - first) * fps_base / fps`. For a centered half-frame shutter, evaluate fast motion at `f - 0.25`, `f` and `f + 0.25` or more densely if needed. Record the camera pose, lens model, focus, contact points, object poses and named events that matter. Store them in keyed animation or a sidecar that Blender, post and sound can all read. Evaluate key motion across the shutter. A render started halfway through should match the same frame in a continuous run. Bake stateful simulations first.
- For a brush or impact, find the first encounter on the resting surface. Use that time and place to drive the response. Anchor the base, increase flex with distance along the stem, lag the tip and damp the rebound. Give adjacent parts the same driving motion with different stiffness. Check the deformed result again. If the camera moves, recompute the event and dependent cues.
- Carry events into sound. For synthesized rustle, shape filtered noise with the speed of sliding contact and decay with the rebound. Give the impact a short transient and the material a resonant tail. Keep ambience continuous across cuts. For slow motion, map the contact through the edit before placing the sound.

## Measure a close pass

From a saved scene, set `BLENDER_SKILL` to the directory containing SKILL.md. Choose the actual mesh and a short frame range. Here the sphere is centered on the active camera, with a radius of 0.03 Blender units. A camera origin can sit several centimeters behind the glass. For a lens housing, paw or moving tool, place an Empty at the center of the intended contact sphere, attach it to the moving part and supply `--probe "Tip"`. Keep the probe and mesh visible in the active view layer.

```sh
blender -b --factory-startup --disable-autoexec shot.blend --python-exit-code 1 \
  -P "$BLENDER_SKILL/scripts/sample_contact.py" -- --surface "Blade" \
  --start 17 --end 26 --substeps 4 --radius 0.03 --out pass.json
```

The report gives the nearest sampled approach, windows within the radius, and world positions with frame, seconds and audio sample times relative to the scene start. Use a new output path per test. Inspect frames bracketing the first contact and increase subdivisions around fast events. A negative gap means the sphere reaches past the nearest surface. Unsigned distance cannot tell which side the probe is on or guarantee continuous collision detection. Use a side view to catch crossings. The check uses evaluated viewport mesh faces. Realize a local copy of instances or use a representative patch. Verify render-only displacement and motion blur in the picture.

Add `--project` to locate the sampled center and nearest point in the active camera. Each sample's `projection` gives normalized `x` and `y` from the lower left, signed `depth` in Blender units and `inside_frame` for the full camera frame including clipping. Coordinates are null at or behind the camera. With a camera probe inspect `nearest`, since the probe itself is at the lens origin. This option requires a perspective or orthographic camera and no render border. A point inside the frame can still be hidden, blurred or lost against the background. Confirm the event in the render.

## Spend detail along the path

Build one convincing specimen at its largest screen size. Derive the outline, thickness, folds and material coordinates from the same structure. For a leaf, run a centerline from stem to tip, vary the cross-section and curl, taper the edge and branch veins from that line. Use the same vein field for relief and transmission. Compare reflected light with light through the blade. Check the underside.

Reuse a small family of variants with stable seeds per asset and per placement. Place clusters by slope, access to light, dampness and neighboring plants. Fit roots to the actual surface. Reserve independent deformable geometry for close interactions. Instance the middle distance and simplify only once the silhouette, shadows and parallax hold. Cache expensive meshes and textures separately so a new camera take keeps the same landscape. For a mechanical example, derive a gear's profile, meshing phase, wear and click times from the same pitch and tooth count.

## Light the space the camera crosses

Use the main light and a believable source of fill in the early proof. In a forest, leave a path for the sun through the canopy. Rotate it in a test and check that light breaks across the path, thin edges transmit it and dense cover stays dark. Check the subject against both bright openings and shade. If the whole frame pulses, compare with exposure locked before changing the light. Add atmosphere only after the ungraded planes read.

Focus on the thing the operator is attending to. A close obstruction can briefly obscure a distant subject without pulling focus. Check near clipping and how much of the image a defocused edge covers. An attractive sharp blade in a viewport can become an opaque wash in the render.

## Render and finish independently

- Test full-resolution crops at the nearest surface, fastest occlusion and brightest backlight. Compare a short run with and without motion blur or filtering. For a long shot, distribute proofs across the whole range before filling gaps.
- When the edit needs it, save scene-linear beauty and depth or mist, plus useful masks. Preserve depth units, lens projection, shutter timing and color settings. Test whether an occluder actually interrupts light shafts. Depth alone describes the first visible surface. Use light visibility or volume integration for shadows in the air.
- Reproject neighboring frames only where correspondence holds. Use the actual lens rays and depth for static geometry, motion vectors or masks for moving parts. Reject disocclusions, cuts and large mismatches. Check fine edges against a single clean frame before committing to temporal filtering.
- For expensive renders, version outputs by build, performance and render settings. Write each frame to a temporary sibling, decode and check its channels, dimensions and finite values, then rename it. Reuse verified frames only from the same version. Inspect suspicious silhouettes against nearby poses. If a fresh process solves a repeatable render failure, bound the batches and retries. Preserve the evidence and report persistent failures.
- Keep source, seeds, dependencies and regeneration steps with the handoff. State what was procedural, what was adapted, and what required external imagery, recorded sound or compositing. Preserve required credits and licenses with reused work.

This approach draws on Daniel Zambrini's [Squirrel View](https://github.com/Zambrini/squirrel-view-opus-5-6), particularly its separation of generated assets, performance, rendering, finishing and synthesized audio.
