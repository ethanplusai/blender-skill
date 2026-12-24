# Blender Skill

Give Codex or Claude Code a shot to make. The skill helps the agent plan the image, build an editable Blender scene, render proofs and decide what to fix.

![A clockwork hummingbird shifts from polished brass into a Blender wireframe and back as a drop forms at its beak](examples/murmuration.gif)

*Murmuration* · Five seconds from the 90-second *Made in Blender* reel. The breakdown uses staged viewport passes. The finished films combine animated geometry, generated textures and backgrounds, and external compositing.

## Install

The default install uses `main`. To try an unmerged branch, use the preview command in the [open pull request](https://github.com/ethanplusai/blender-skill/pulls).

```sh
npx skills add ethanplusai/blender-skill
```

Choose your agent and where to install. This repository contains one skill, `blender`, with its own reference image tools.

If you prefer Claude Code’s plugin installer, run this in Claude Code instead.

```text
/plugin install blender --marketplace ethanplusai/blender-skill
```

The skill runs Blender on your computer. Install Blender and make the `blender` command available to the agent. For movies, add `ffmpeg` and `ffprobe`. The examples were made with Blender 5.3.

## Try a first shot

> Use the Blender skill to make a six-second shot inside an abandoned observatory. A thin crescent of sunlight travels across a brass dial. When it disappears, the instrument stops ticking. Let me approve one reference frame before you build. Deliver a 960 × 540 movie with sound and the editable scene.

For a moving shot, you can start in 3D and build the world around the lens.

> Use the Blender skill to push through rain-wet grass at sunrise. A blade catches the lens, slips away and springs back. Build everything with code. Show me a short proof of the encounter before rendering the whole shot.

Already have a scene? Give the agent the original file and a specific thing to protect.

> Keep the camera move and the timing. The painted scale looks like a sticker when the light crosses it. Compare the same three frames before and after your fix. Save a new version only if the change reads in the full shot.

## Inside the workflow

| | |
| --- | --- |
| ![A worker faces a captive sun in an industrial hall](examples/day-shift.jpg) | **Day Shift** · Let the light tell the story. A bright core should also light the suit, the mist and the steel around it. [Plan the shot](skills/blender/references/direction.md) |
| ![A giant astronaut kneels over a flooded field](examples/soft-landing.jpg) | **Soft Landing** · Check the exact frame of contact. If the hand touches water, the reflection, ripple and flash need to agree. [Inspect the build](skills/blender/references/build.md) |
| ![A night train follows a bridge into an inverted city](examples/night-train.jpg) | **Night Train** · Use geometry where parallax changes the view. A distant skyline can be projected if it holds up through the move. [Build from a reference](skills/blender/references/rebuild.md) |

The agent can start from an idea, an approved image or an existing render. For revisions it can compare matching frames side by side, hide which version is which, and keep the first take when a change loses what worked. [Read the skill](skills/blender/SKILL.md) · [Review a film](skills/blender/references/finish.md) · [Run a comparison](skills/blender/references/trial.md)

### When the camera moves through the set

The [procedural workflow](skills/blender/references/procedural.md) starts with a short 3D test of the hardest interaction. The camera path determines which surfaces need detail. A shared timeline keeps the animation, focus and sound together. A [Blender script](skills/blender/scripts/sample_contact.py) measures how close an animated point or sphere comes to a deforming mesh between frames.

A piano hammer can touch the string exactly and still disappear in the shadows. The skill [reviews the strike twice](skills/blender/references/procedural.md#separate-the-action-from-the-camera), once through the audience’s eyes and once from the side. The agent can then change the camera while preserving a convincing performance, or repair the contact without losing a strong shot.

This workflow draws on Daniel Zambrini’s [Squirrel View](https://github.com/Zambrini/squirrel-view-opus-5-6). Its source is a useful worked example. The skill runs independently.

## Image tools and permissions

You can supply your own art. The bundled image CLI is optional and uses Python 3.11+ and `uv`. Auto mode uses an existing Codex sign-in and stops if it is unavailable. Reference images sent to a remote generator leave your machine.

- **Local generation** on Apple Silicon requires both `--backend local` and `--allow-model-download`. The first run may install mflux and download about 7 GB of model weights.
- **Hosted providers** require explicit selection, use macOS Keychain for provider keys and may incur charges. Keep keys out of chat.
- **Review tools** can render selected frames, build comparison sheets and check a movie for repeated frames or audio drift. [Commands and examples](skills/blender/references/frames.md)

## Development

Run the offline fixture tests from a checkout. The Python tests need Pillow and pytest. The Node tests use the installed Blender and FFmpeg executables and skip those cases if the tools are missing.

```sh
uv run --no-project --with pytest --with 'pillow>=10,<13' python -m pytest -q tests
node --test tests/blender/*.test.mjs
claude plugin validate .
```

[MIT license](LICENSE) for the skill and its code.
