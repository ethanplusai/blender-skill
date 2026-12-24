---
name: blender
description: "Direct and build photoreal Blender stills, products, environments, characters, cinematic shots and short films. Covers procedural 3D from code, first-person camera moves and physical interactions. Use for Blender art direction, storyboards, generating reference images for a 3D build, matching a photograph, fixing synthetic lighting or materials, animation, sound and render breakdowns. A brief or concept request can stop at visual development."
---

# Blender

Start with the viewer. What should they notice, feel or understand? Follow the user's style, format and degree of creative control. Keep approved choices, including motion. Treat the user's preferred take as the starting point even when reviewers favored another. Use only the guidance the work needs.

## Start from what you have

**A procedural build or a close camera move.** For scenes built from code, or when physical contact or changing occlusion drives the shot, use the [procedural workflow](references/procedural.md). For motion, prove the hardest few seconds in 3D before dressing the whole set. Use the same timed action for camera, contact, light and sound. For code-only work, use Blender proofs as visual targets and respect the requested limits on assets and generation.

**An open look or a concept request.** Pick the moment and the visible evidence that tells the story. A still may be enough. Inspect supplied art first. When the open question is the look and image generation fits the brief, generate a photographic target before investing in detail. Use native image generation in Codex, or the [bundled image CLI and comparison tools](references/frames.md) in other agents. Show options if the user wants to direct. Stop at concepts when requested. Otherwise choose and proceed. For a film, carry identity and lighting across the [key changes in the shot](references/direction.md).

**An approved design.** Make a first take in Blender. Give the artist the brief, targets, delivery constraints and room to solve the shot. Match perspective, scale and the defining feature. Build what changes silhouette, occlusion, contact or reflections. Include the intended light and the full action early enough to judge them together. Use [asset separation and projection](references/rebuild.md) only when allowed and the image holds through the entire shot. Respect fully modeled requests. Never present a generated reference as a render.

**An existing take.** Go straight to the pictures. Leave the working scene intact. If the user requested a specific change, make that change and check what it affects. For open-ended polish, decide whether to intervene first.

## Review with fresh eyes

Look at the actual output at viewing size before reading the builder's explanation. A fresh reviewer can do this from the brief, target and render alone. Working solo, put the construction notes aside. For motion, watch the action through its outcome. What reads immediately? What already works and must survive?

When an interaction carries the shot, [check it twice](references/procedural.md#separate-the-action-from-the-camera). Watch once at speed, muted and uncropped. Can you tell what changed, what caused it and how it ended? Separately inspect the moving surfaces around contact, including between frames. If only one check fails, protect the one that passed. Keep the strongest staging while fixing the mechanics, or keep the verified motion while finding a clearer view. Recheck both together before selecting a take.

- **It delivers.** Keep it and verify the export. A difference from the reference matters when it changes the requested result. If the user invites further polish and you can name a visible gain, try one alternative on a copy within budget. Preserve what they liked. Skip the experiment if the difference is only a matter of taste.
- **Something specific breaks the shot.** Point to the frame or region and say how it affects the viewer. Choose the most consequential fix. Give the artist the problem, what to protect and a visible test of success. Leave implementation open when several solutions could work.
- **You cannot tell yet.** Get the missing view or run a [reversible diagnostic](references/build.md) that distinguishes plausible causes. Restore the scene afterwards. If evidence is unavailable, state the uncertainty and preserve the best verified take.

Go deeper only where the evidence points. For lost detail, compare the [subject crop and full frame](references/frames.md). If the crop works, look for a competing light or overlap in the wider image. For weak material response, implausible scale or broken contact, use the relevant [realism checks](references/build.md). For a confusing action, revisit [staging and timing](references/direction.md).

## Choose the take

Compare the original and revision at the same size, angle and moments against the target. For a close call, use a [blind comparison](references/frames.md). Judge the subject and the whole shot before revealing the labels. If those judgments differ, follow the user's priority. Check both the intended improvement and the strongest part of the original. Inspect neighboring frames and the end of the action. Keep the revision when the gain is visible and the protected qualities survive. On a tie, regression or inconclusive result, keep the proven take. Reopen the decision if a required change is still missing. Report unresolved issues.

Verify the requested files. Reopen the scene with its assets, inspect exported stills and play films with sound at normal speed. See [finishing and delivery](references/finish.md) for export, audio and optional breakdowns. Identify generated art, reused work, external finishing, checks performed and any unverified work. Use the [evaluation procedure](references/trial.md) for controlled comparisons.
