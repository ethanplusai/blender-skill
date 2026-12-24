"""Sample a point or sphere against one evaluated mesh in world space, inside Blender."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree


def nearest_surface(obj, position):
    # World-space triangles keep distances correct under nonuniform parent scale.
    mesh = obj.to_mesh()
    try:
        if not mesh or not mesh.polygons:
            raise ValueError(f"{obj.name!r} has no evaluated faces. Realize instances first.")
        mesh.calc_loop_triangles()
        world = obj.matrix_world
        tree = BVHTree.FromPolygons(
            [world @ v.co for v in mesh.vertices],
            [tuple(t.vertices) for t in mesh.loop_triangles], all_triangles=True)
        point, _, _, distance = tree.find_nearest(position)
        if point is None or not math.isfinite(distance):
            raise ValueError(f"No usable surface on {obj.name!r}")
        return point, distance
    finally:
        obj.to_mesh_clear()


def camera_projection(scene, graph, center, nearest):
    if not scene.camera or scene.camera.type != "CAMERA":
        raise ValueError(f"--project requires an active camera at frame {scene.frame_current}")
    camera = scene.camera.evaluated_get(graph)
    if camera.data.type not in {"PERSP", "ORTHO"}:
        raise ValueError("--project requires a perspective or orthographic camera")
    render = scene.render
    if render.use_border or render.use_multiview:
        raise ValueError("--project requires a single view with no render border")
    projection = camera.calc_matrix_camera(
        graph, x=render.resolution_x, y=render.resolution_y,
        scale_x=render.pixel_aspect_x, scale_y=render.pixel_aspect_y)
    origin = camera.matrix_world.translation
    view = camera.matrix_world.to_3x3().normalized().inverted()

    def project(point):
        # Subtract first so the camera's own origin stays exactly at zero depth.
        local = view @ (point - origin)
        depth = 0.0 - local.z
        if depth <= 0:
            return dict(x=None, y=None, depth=depth, inside_frame=False)
        clip = projection @ local.to_4d()
        x, y = (clip.x / clip.w + 1) / 2, (clip.y / clip.w + 1) / 2
        inside = (camera.data.clip_start <= depth <= camera.data.clip_end and
                  0 <= x <= 1 and 0 <= y <= 1)
        return dict(x=x, y=y, depth=depth, inside_frame=inside)

    return dict(camera=camera.name, center=project(center), nearest=project(nearest))


def sample(scene, args, tick):
    frame, part = divmod(tick, args.substeps)
    subframe = part / args.substeps
    scene.frame_set(frame, subframe=subframe)
    if scene.frame_current != frame:
        raise ValueError(f"Unsupported frame {frame}")
    probe = scene.objects.get(args.probe) if args.probe else scene.camera
    if probe is None:
        raise ValueError(f"No probe or active camera at frame {frame}")
    surface = scene.objects[args.surface]
    if probe == surface:
        raise ValueError("Choose a probe separate from the surface")
    graph = bpy.context.evaluated_depsgraph_get()
    for obj in (probe, surface):
        if obj.name not in bpy.context.view_layer.objects or not obj.visible_get():
            raise ValueError(f"{obj.name!r} must be visible in the current view layer")
    center = probe.evaluated_get(graph).matrix_world.translation.copy()
    point, distance = nearest_surface(surface.evaluated_get(graph), center)
    seconds = (frame - scene.frame_start + subframe) * scene.render.fps_base / scene.render.fps
    row = dict(frame=frame + subframe, seconds=seconds, audio_sample=round(seconds * args.sample_rate),
               probe=probe.name, center=list(center), nearest=list(point), distance=distance,
               gap=distance - args.radius)
    if args.project:
        row["projection"] = camera_projection(scene, graph, center, point)
    return row


def measure(scene, args):
    surface = scene.objects.get(args.surface)
    if surface is None or surface.type != "MESH":
        raise ValueError(f"Expected a mesh named {args.surface!r}")
    if args.probe is not None and args.probe not in scene.objects:
        raise ValueError(f"No probe named {args.probe!r}")
    rows, windows = [], []
    original = scene.frame_current, scene.frame_subframe
    try:
        for tick in range(args.start * args.substeps, args.end * args.substeps + 1):
            row = sample(scene, args, tick)
            if row["gap"] <= 0:
                if not rows or rows[-1]["gap"] > 0 or rows[-1]["probe"] != row["probe"]:
                    windows.append(dict(probe=row["probe"], first=row["frame"]))
                windows[-1]["last"] = row["frame"]
            rows.append(row)
    finally:
        scene.frame_set(original[0], subframe=original[1])
    return dict(surface=args.surface, radius=args.radius, substeps=args.substeps,
                first_frame=scene.frame_start, fps=scene.render.fps, fps_base=scene.render.fps_base,
                sample_rate=args.sample_rate, closest=min(rows, key=lambda row: row["gap"]),
                windows=windows, samples=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--surface", required=True, help="evaluated mesh in the active view layer")
    parser.add_argument("--probe", help="object origin to track (defaults to the active camera)")
    parser.add_argument("--project", action="store_true",
                        help="project center and nearest into the full camera gate (perspective or "
                             "orthographic). Normalized x/y start at the lower left and are null "
                             "at or behind the camera plane. inside_frame includes clipping, "
                             "without testing visibility or occlusion.")
    parser.add_argument("--radius", type=float, default=0., help="sphere radius in Blender units")
    parser.add_argument("--start", type=int, required=True, help="first absolute frame")
    parser.add_argument("--end", type=int, required=True, help="last absolute frame, inclusive")
    parser.add_argument("--substeps", type=int, default=4, help="intervals per frame")
    parser.add_argument("--sample-rate", type=int, default=48000, help="audio samples per second")
    parser.add_argument("--out", type=Path, required=True, help="new JSON file")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if not bpy.data.filepath:
        parser.error("load a saved .blend before running this script")
    if not math.isfinite(args.radius) or args.radius < 0:
        parser.error("--radius must be finite and nonnegative")
    if args.end < args.start or args.substeps < 1 or args.sample_rate < 1:
        parser.error("require start <= end, positive substeps and a positive sample rate")
    try:
        path = args.out.expanduser().absolute()
        if path.exists():
            raise ValueError(f"Output already exists at {path}")
        report = measure(bpy.context.scene, args)
        payload = json.dumps(report, indent=2, allow_nan=False)
        with path.open("x", encoding="utf-8") as stream:
            stream.write(payload + "\n")
    except (OSError, RuntimeError, ValueError, OverflowError) as exc:
        parser.error(str(exc))
    print(f"{path}  closest frame {report['closest']['frame']:g}, gap {report['closest']['gap']:.6g}")


if __name__ == "__main__":
    main()
