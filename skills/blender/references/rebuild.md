# Turn the approved frame into assets

Pick the technique that meets the brief. For pure modeled work the images stay on the reference board. For a photographic shot with a known camera path, the following hybrid approach can carry detail without sacrificing motion. Tell the user which approach the work uses.

## Make an asset list from what the lens will see

For a still, distinguish a visible contour from a painted surface change. Model thin edges, recesses and the thickness of transparent parts. Give reflective surfaces something to reflect outside the frame. For a reusable asset, test more than one angle even when the approved shot is fixed.

Read the target at three distances. Trace the outline at thumbnail size. At shot size identify overlapping planes, the direction of cast shadows, and what can be seen through glass or in water. At full size inspect the surface that fills the closest frame. For each visible part record three things.

| Part | What must move in Blender | What can come from an image |
| --- | --- | --- |
| Still life of a ceramic cup | Lip profile, handle attachments, contact ring, actual liquid surface | Glaze pattern without highlights and an out-of-focus distant wall |
| Bird at a feeder | Wing hinges, rigid overlapping feathers, a watch movement, beak, glass wall, changing liquid contact and highlights | Empty greenhouse, enamel markings and local feather color |
| Giant suit in a flooded field | Helmet shell and rim, lens, hose, glove, contact ripples and reflection | Clear valley, fill for a cloud layer behind the lens, separate surface studies of glove and rim |
| A wall of monitors | Thick housings, curved glass, the car, tires, road and light spill | One undivided image of the eye sampled across all the screens, a cleaned distant lot and artwork for the rear panels of the car |

Draw a line around anything that casts a shadow, gets uncovered, crosses another object or changes reflection. Assign it geometry and depth. Follow a ray through the whole shot. If the lens can get behind a surface, budget for the back, its thickness and texture. Use a still only where the viewing cone permits it.

## Generate the missing views

Use the approved image as the reference for separate, narrowly scoped asset requests. See [the image commands](frames.md). Inspect every result for changed perspective and unwanted copies of the subject.

- **Empty environment.** Remove the moving subject, its reflections and its shadow. Reconstruct the hidden area. Lock the sun, horizon, architectural edges, exposure and focal length. Request enough extra area for the widest lens. Set distant sky, middle architecture and any close ground at their own depths.
- **Macro evidence.** Ask for the exact part from the same angle. Keep the seam layout, wear pattern, proportions and material identity. A close-up reference often reveals the need for a rolled lip, gasket, contact pad or second wall. Model it.
- **Source art.** Ask for the content that exists before the effect. For the monitor wall, request a continuous eye without screens, scan lines, borders or glare. Give each tube its own patch of the same moving image, then add curvature, scan behavior, glass reflections, dropouts and spill. Move an entire signal coherently before adding unit-to-unit imperfections.

## Project once when that serves the shot

1. Save the reference camera at the matched frame. Check aspect, sensor fit, shift and any crop. Align the proxy to at least three landmarks. Use a denser mesh for curved or strongly receding surfaces.
2. At the reference pose, create a dedicated UV map on the visible faces. For each polygon loop, transform its vertex into world space with the object's matrix. Blender's `world_to_camera_view(scene, camera, point)` returns normalized x and y from the lower left and a depth. Write x and y into the corresponding UV loop. Top-left image measurements require flipping y once. Check for negative depth, grazing angles, occluded faces and coordinates outside the image before assigning the material.
3. Keep these UVs on the surface while it moves. Bind each rigid part separately. For a deforming object use a stable rest topology and confirm the mapping survives the modifiers. Avoid a live projection from the moving shot camera. Protect the far side with its own texture and place blends along physical seams. Use a checker pass and a small orbit to reveal shear.
4. Treat the source as a lighting reference. Separate surface color from baked highlights and cast shadows wherever the lighting changes. Keep specular, occlusion, glass, transmission and contact physically responsive. For an image-lit environment, use a reflection source that contains what the subject would see off camera.
5. Inspect at the widest angle, closest approach and fastest turn. A rim creeping across a visor, a second shadow or a mirrored word is a repair target. Repair the mesh, UVs, mask or reflection source before adding fog, grade or grain.

For external effects, export per-frame camera and object transforms at the render aspect and the evaluated mesh when it deforms. Keep scratches in object space, spray in world space and lens dust in camera space. Depth-test effects against foreground geometry. Keep the clean render, the effect pass and a description of the composite so the artist can revise them.
