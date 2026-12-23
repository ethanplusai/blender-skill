# Finishing and delivery

## Stills

Render the selected view with the final aspect, lens, sampling and color transform. Check the full frame and a full-resolution crop of the focal surface, a contact edge and the deepest relevant shadow. Open the actual delivery image. Check dimensions, highlights, black levels and texture detail after conversion. If transparency was requested, composite over light and dark grounds to check edges. When retouching is expected, preserve a high dynamic range master and the requested passes alongside the viewing copy.

Compare the result side by side with the reference. Match the intended emphasis even if the model has changed a physically impossible detail. State that change. If a reflection or projection looks convincing only from this angle, identify that limit when handing over an editable scene. Reopen the scene and check its linked images.

## Films and animation

For a procedural sequence, keep the [performance, frame cache and sound cues](procedural.md) together so a new grade or mix can reuse the approved render.

1. Test the hardest and quietest frames, then render a short consecutive segment before spending the full render budget. Check actual render time, samples, memory and available disk. Use a resumable sequence when practical. Confirm the frame range and rate, including any handles needed for the edit.
2. Match screen direction, light and exposure across cuts. Play the sequence at speed. Watch for missed steps, clipped motion, drifting detail and accidental holds. Check the camera motion and surface motion separately. Inspect foreground crossings and the few frames around an impact.
3. For sound, establish the space, then add physical cues timed to the action. A large distant event can arrive after its light. A small mechanism needs local contact and a decay that fits its enclosure. Carry selected sounds across cuts. Make room for silence or a change of perspective before adding music. Keep the user's existing mix when the brief locks it.
4. Match the approved color transform and signal the encoded color space correctly. Compare a decoded frame to its source. Check the picture and sound of the actual file together, including the opening and the end. Listen for missing tails, distortion or dialogue hidden by the score. Read the meter and listen at ordinary playback volume.
5. Verify the export with Python 3, ffmpeg and ffprobe. Supply only the delivery expectations that apply. For example, a nine-second shot at 24 fps contains 216 frames.

```sh
python3 "$BLENDER_SKILL/scripts/check_movie.py" film.mp4 --frames 216 --fps 24 --size 1920x1080
```

Inspect warnings and verify that promised sound exists. A static composition may be intentional. A successful decode cannot tell whether a movement feels alive. When playback review is unavailable, report that limit and inspect consecutive frames around important events.

## Only for a requested seamless loop

Deliver frames 1 through N. Use `(frame - 1) / N` for periodic state. Verify the next virtual pose at N+1 against frame 1 and exclude N+1 from the export. Match the velocity as well as position, including shutter samples outside the range. Check lighting, focus, simulation state and reflections. Plan a motivated occlusion when the action itself cannot repeat. Wrap room tone and reverb across the boundary, then check decoded audio for priming or padding.

Add `--loop` to the movie check. It compares the first and last frames and audio samples against nearby motion and sound. Very large changes may indicate a jump. Very small ones may indicate a held frame. Review several passes with sound and one muted.

## Only for a requested breakdown

Match the camera and pose of the finished frame to a genuine viewport capture or rendered pass. Reveal the decisions that changed the image, such as the bare silhouette, bevels, surface response, local light, volume and grade. Let each change read at speed. Show the effect and its cause in the same area of the frame. For a moving reveal, render matching clay, selection and light passes from the same evaluated camera, including its lens model and shutter. An off-axis cutaway can show the hidden mechanism, the lens path or a deformation in slow motion. Resume the original action on the next source frame and carry the ambience through the cut. Distinguish a staged edit from a live recording. Credit projection art and external compositing in the handoff. Follow the user's direction on timing, music and titles.
