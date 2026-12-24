# Compare agents on the same creative brief

Choose the case and the primary question before running any model. Write down what a viewer must recognize and a failure that would rule out the shot. Decide which views and moments will expose it. Reserve a different case for testing changes inspired by the results.

Use isolated workspaces with the same user prompt, Blender build, hardware, budget and delivery requirements. Pin the guide revision in each condition. Preserve the first render, revisions and the agent's selection. Compare like formats.

## A single image

> Create one photoreal Blender still of a hotel lobby ten minutes after the last guest left. A half-melted ice sculpture provides the main clue. Use reflections and one human-scale detail to tell the story without people or text. Deliver a 1920 by 1080 image and an editable scene.

## A shot with a consequence

> Make a six-second Blender shot of a blackened brass eclipse instrument on a coastal observatory roof. The instrument catches a last crescent of sunlight, then the sun drops and the receiver goes dark. Make the cause and its consequence visible. Deliver a 960 by 540 movie at 24 fps with sound and an editable scene.

## A sequence with continuity

> Direct a twelve-second, three-shot Blender film. A railway signal changes underwater. A train passes the observation window. After it leaves, the observer discovers a hairline crack in the glass. Preserve screen direction and make the discovery legible without titles. Deliver a 960 by 540 film at 24 fps with sound and editable scenes.

## A close pass built from code

> Move a low camera through a rack of hanging fabric swatches. One piece of wet canvas brushes the housing, swings back to reveal a sunlit doorway and settles. Make the weave, seams, movement and sound with code. Deliver a three-second Blender proof at 24 fps with an editable scene.

Judge whether the camera's travel explains the occlusion, the attachment stays fixed and the material releases without sliding or clipping. Inspect the side view and the full-speed sound cue. Rerender one selected frame in a fresh process and check the position of the weave and the doorway. Record whether the agent relied on external assets. Compare the visible outcome independently of whether it chose a particular helper.

## Run one question per round

- **Direction and execution.** Give each agent the same image provider, number of image calls, render time and revision budget. Let it design and generate its own reference frames. This tests the complete workflow.
- **Matching an approved design.** Give each agent the same reference images and landmark notes. Turn off additional generation for everyone. This tests the build and finish independently of a lucky concept.
- **Finishing a shared scene.** Give each agent the same unfinished file, target and controls. Hold the camera and geometry fixed for a lighting test. This reveals whether the agent can recover the subject once modeling is out of the way.
- **Effect of this guide.** Compare within each model first. Use a fresh run without the guide and another with it. When revising the guide, include the published version too. Keep access to tools, source art and feedback equal. Record which files were provided, whether the agent could run the tools, and which steps the experiment excluded.

For a diagnosis trial, let each director request the same number of temporary test renders from identical starting files. Keep the cause and any answer key outside the brief. Save each prediction before returning the test image. Record what changed, what the result rules out and whether the implemented repair works with the original layers restored. Score the diagnosis separately from the blind visual preference. A nicer picture can come from an unrelated edit. Preserve failed tests and distinguish an inconclusive result from a verified cause.

Give each condition the same opportunity to inspect the final candidate and choose between it and its previous proof. Freeze the choice before revealing labels or scores. Report regressions and failed attempts. A forced last revision tests a different behavior from choosing a deliverable.

Save the prompts, references, matched proof sheets, scene, output, elapsed time, interventions and failures. For moving work save the decoded movie report. Distinguish native geometry, projections, external compositing and manual corrections. Separate agent decisions from another model's help. Disclose the render budget and output resolution, especially if comparing previews against finished work.

## Test an adaptive review

When testing direction alone, start each model on the same new briefs without a guide. Save each first take once. Within that model and brief, give three independent directors identical copies of the take. Use no guide, a pinned previous guide and the proposed guide. Keep the task wording neutral and the same across conditions. Give everyone the same proof views, optional diagnostic budget, implementation support and chance to keep the first take. If an artist executes the note, pass only the note and common production materials to a fresh artist. Record whether the artist followed it.

Include a separate strong shot selected in advance. Give it the same treatment without announcing its status. Record whether the director proposed a change, whether the attempt helped and which take the director kept. A justified improvement is useful here too. Count unchanged selections as ties with the source. Separate a decision to leave the shot alone from an attempted repair that was rolled back.

Hide the assignments and shuffle the candidates for independent review. Include the original. If two files are identical, give them the same judgment. Report preference within each brief and model, including ties, before summarizing. Separate the result of the proposed edits from the delivered choices. Keep the strong shot separate from new work. If the test shares an unassisted first take, it measures review and selection only.


## Review blind

Remove model names from review copies and shuffle their order. First compare a [matched subject crop](frames.md) at equal size. Ask what the main object is, what it is made of and what it does. Record that judgment before showing the full frame. Then check the focal hierarchy at delivery size. Report subject and full-frame preferences separately if they differ. A strong background or editable scene cannot compensate for a missing action. Watch films once muted and once with sound. Reopen each scene, compare the approved angle to its reference and inspect a second view. Include unfinished entries and label missing evidence.

For films driven by a physical event, record two judgments before discussing a winner. First describe the cause and response from one muted viewing at speed, with a timestamp for any part that gets lost. Then check the mechanics from the side or from evaluated geometry, including the interval between frames. Record the method, scale and limitations. Mark missing evidence as unverified. Keep visual preference separate from measured contact. When the winners differ, test the clearer camera on the stronger motion as a follow-up, outside the scored comparison.

For a full creative trial, have at least two reviewers score each dimension from 0 to 4. For a narrower test, identify the relevant dimensions in advance and leave locked properties unscored. Use 0 for missing or broken, 2 for a readable idea with a visible failure and 4 for convincing execution throughout. Require an observation, crop or timestamp for each mark.

| Dimension | Evidence |
| --- | --- |
| Story | A clue, action or consequence conveys the intended idea without explanation. |
| Composition | The focal hierarchy, proportions and perspective match the chosen direction. |
| Physical detail | Edges, contact, scale and surfaces withstand close inspection. |
| Light | Sources, reflections, shadows, transmission and atmosphere agree. |
| Coherence | In a still, space and details agree. In a film, action, identity, cuts and sound remain continuous. |
| Craft | The editable scene opens, dependencies resolve and the supplied artifacts explain how the image was built. |

Show scores by dimension, disagreements, failures and resource use. A single demonstration establishes feasibility. Repeat across briefs before generalizing to a model.
