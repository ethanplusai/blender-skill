import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const tool = fileURLToPath(new URL('../../skills/blender/scripts/render_proofs.py', import.meta.url));
const haveBlender = spawnSync('blender', ['--version']).status === 0;

function fixture(t) {
  const dir = mkdtempSync(join(tmpdir(), 'blender-proof-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const run = (...args) => spawnSync('blender', [
    '--factory-startup', '-b', '--disable-autoexec', '-t', '2', '--python-exit-code', '1', ...args,
  ], { cwd: dir, encoding: 'utf8', timeout: 60000 });
  return { dir, run };
}

test('measures the evaluated mesh, handles near clipping and protects earlier proofs',
  { skip: !haveBlender }, t => {
    const { dir, run } = fixture(t);
    const setup = run('--python-expr', [
      'import bpy as b, os',
      's=b.context.scene',
      's.render.engine="CYCLES"',
      's.cycles.use_denoising=False',
      's.render.resolution_x=s.render.resolution_y=64',
      's.camera.location=(0,0,5)',
      's.camera.rotation_euler=(0,0,0)',
      's.camera.data.type="ORTHO"',
      's.camera.data.ortho_scale=4',
      'o=b.data.objects["Cube"]',
      'o.scale.x=.5',
      'o.keyframe_insert("location",frame=1)',
      'o.location.z=5',
      'o.keyframe_insert("location",frame=2)',
      'b.ops.wm.save_as_mainfile(filepath=os.path.abspath("test.blend"))',
    ].join('\n'));
    assert.equal(setup.status, 0, setup.stdout + setup.stderr);
    const original = readFileSync(join(dir, 'test.blend'));
    const render = () => run('test.blend', '-P', tool, '--', '--out', 'test-proof', '--frames',
      '1', '2', '--track', 'Cube', '--samples', '1', '--percent', '50');
    const result = render();
    assert.equal(result.status, 0, result.stdout + result.stderr);
    const path = join(dir, 'test-proof', 'proofs.json');
    const { frames } = JSON.parse(readFileSync(path, 'utf8'));
    assert.equal(frames[0].width, 32);
    assert.equal(frames[0].height, 32);
    assert.deepEqual(frames[0].track.mesh_box, { left: .375, top: .25, width: .25, height: .5 });
    assert.equal(frames[1].track.mesh_box, null);
    const second = render();
    assert.ok(second.status > 0);
    assert.match(second.stdout + second.stderr, /File exists|already exists/i);
    assert.deepEqual(JSON.parse(readFileSync(path, 'utf8')).frames, frames);
    assert.deepEqual(readFileSync(join(dir, 'test.blend')), original);
  });

test('pairs real proofs with one reversible change per frame', { skip: !haveBlender }, t => {
  const { dir, run } = fixture(t);
  const setup = run('--python-expr', [
    'import bpy as b, os',
    's=b.context.scene',
    's.render.engine="CYCLES"',
    's.cycles.use_denoising=False',
    's.cycles.samples=1',
    's.render.film_transparent=True',
    's.render.image_settings.color_mode="RGBA"',
    's.render.resolution_x=s.render.resolution_y=48',
    's.camera.location=(0,0,5)',
    's.camera.rotation_euler=(0,0,0)',
    's.camera.data.type="ORTHO"',
    's.camera.data.ortho_scale=6',
    'o=b.data.objects["Cube"]',
    'o.location.x=-1.25',
    'm=o.modifiers.new("Extra cube", "ARRAY")',
    'm.relative_offset_displace.x=1.25',
    'b.ops.wm.save_as_mainfile(filepath=os.path.abspath("pair.blend"))',
  ].join('\n'));
  assert.equal(setup.status, 0, setup.stdout + setup.stderr);
  const original = readFileSync(join(dir, 'pair.blend'));
  for (const [id, flags, expected] of [
    ['hide', ['--hide-object', 'Cube'], { object: 'Cube', property: 'hide_render', value: true }],
    ['disable', ['--disable-modifier', 'Cube', 'Extra cube'],
      { object: 'Cube', modifier: 'Extra cube', property: 'show_render', value: false }],
  ]) {
    const result = run('pair.blend', '-P', tool, '--python-expr',
      'import bpy as b; o=b.data.objects["Cube"]; assert not o.hide_render and o.modifiers[0].show_render',
      '--', '--out', id, '--frames', '1', '2', ...flags);
    assert.equal(result.status, 0, result.stdout + result.stderr);
    const { frames, diagnostic } = JSON.parse(readFileSync(join(dir, id, 'proofs.json'), 'utf8'));
    assert.deepEqual(diagnostic, expected);
    assert.deepEqual(frames.map(f => f.frame), [1, 2]);
    for (const frame of frames) {
      assert.equal(frame.file, `frame_000${frame.frame}.png`);
      assert.deepEqual(frame.diagnostic, {
        file: `frame_000${frame.frame}_diagnostic.png`, width: frame.width, height: frame.height,
      });
    }
  }
  // Count opaque pixels. Both controls must contain two cubes, even after the first override.
  const pixels = run('--python-expr', [
    'import bpy as b, os',
    'def area(path):',
    '    return sum(b.data.images.load(os.path.abspath(path)).pixels[3::4])',
    'for f in ("0001", "0002"):',
    '    for mode in ("hide","disable"):',
    '        path=f"{mode}/frame_{f}"',
    '        a=area(path+".png")',
    '        d=area(path+"_diagnostic.png")',
    '        assert 450 < a < 580, a',
    '        assert (d == 0 if mode == "hide" else 210 < d < 300), d',
  ].join('\n'));
  assert.equal(pixels.status, 0, pixels.stdout + pixels.stderr);
  assert.deepEqual(readFileSync(join(dir, 'pair.blend')), original);
});

test('rejects missing, ineffective and combined diagnostics', { skip: !haveBlender }, t => {
  const { dir, run } = fixture(t);
  const hide = ['--hide-object', 'Cube'];
  const disable = ['--disable-modifier', 'Cube', 'Repeat'];
  for (const [id, setup, flags, error] of [
    ['object', '', ['--hide-object', 'Missing'], /No object named/],
    ['modifier', '', disable, /No modifier named/],
    ['hidden', 'o.hide_render=True', hide, /already hidden/],
    ['collection', 'o.users_collection[0].hide_render=True', hide, /already hidden/],
    ['off', 'o.modifiers.new("Repeat","ARRAY").show_render=False', disable, /already disabled/],
    ['keyed', 'o.keyframe_insert("hide_render",frame=1)', hide, /Animation overrides/],
    ['both', '', [...hide, ...disable], /not allowed with argument/],
  ]) {
    const result = run('--python-expr', [
      'import bpy as b, os',
      's=b.context.scene',
      's.render.engine="CYCLES"',
      's.cycles.use_denoising=False',
      's.cycles.samples=1',
      's.render.resolution_x=s.render.resolution_y=16',
      'o=b.data.objects["Cube"]',
      setup,
      'b.ops.wm.save_as_mainfile(filepath=os.path.abspath("validation.blend"))',
    ].join('\n'), '-P', tool, '--', '--out', id, '--frames', '1', ...flags);
    assert.ok(result.status > 0, id);
    assert.match(result.stdout + result.stderr, error);
    assert.equal(existsSync(join(dir, id, 'proofs.json')), false);
  }
});

const contact = fileURLToPath(new URL('../../skills/blender/scripts/sample_contact.py', import.meta.url));

test('measures subframe contact on a scaled shape key and timestamps it from the shot start',
  { skip: !haveBlender }, t => {
    const { dir, run } = fixture(t);
    const setup = run('--python-expr', [
      'import bpy as b, os',
      's=b.context.scene',
      's.render.fps=24',
      's.render.fps_base=1.001',
      's.frame_start=11',
      's.camera.data.type="PANO"',
      's.camera.location=(0,0,1.6)',
      'p=b.data.objects.new("Tip",None)',
      's.collection.objects.link(p)',
      'p.parent=s.camera',
      'p.location=(0,0,-.6)',
      's.camera.rotation_euler=(0,0,0)',
      's.camera.scale=(1,1,1)',
      'b.ops.mesh.primitive_plane_add()',
      'o=b.context.object',
      'o.scale=(4,2,.5)',
      'o.shape_key_add(name="Basis")',
      'k=o.shape_key_add(name="Flex")',
      'for v in k.data: v.co.z=4',
      'for i,value in [(13,0),(14,1),(15,0)]:',
      '    k.value=value',
      '    k.keyframe_insert("value",frame=i)',
      's.frame_set(12, subframe=.25)',
      'b.ops.wm.save_as_mainfile(filepath=os.path.abspath("brush.blend"))',
    ].join('\n'));
    assert.equal(setup.status, 0, setup.stdout + setup.stderr);
    const saved = readFileSync(join(dir, 'brush.blend'));
    const measure = (out, ...flags) => run('brush.blend', '-P', contact, '--python-expr',
      'import bpy; s=bpy.context.scene; assert s.frame_current==12 and s.frame_subframe==.25',
      '--', '--out', out, '--surface', 'Plane', '--start', '13', '--end', '15', ...flags);
    const read = name => JSON.parse(readFileSync(join(dir, name), 'utf8'));
    const fromCamera = measure('camera.json', '--substeps', '1');
    assert.equal(fromCamera.status, 0, fromCamera.stdout + fromCamera.stderr);
    assert.equal(read('camera.json').closest.probe, 'Camera');
    assert.ok(Math.abs(read('camera.json').closest.distance - .4) < 1e-5);
    const fromTip = measure('tip.json', '--probe', 'Tip', '--radius', '.05', '--substeps', '4');
    assert.equal(fromTip.status, 0, fromTip.stdout + fromTip.stderr);
    const { samples, windows } = read('tip.json');
    assert.equal(samples.length, 9);
    assert.deepEqual(windows, [
      { probe: 'Tip', first: 13.5, last: 13.5 },
      { probe: 'Tip', first: 14.5, last: 14.5 },
    ]);
    assert.equal(samples[2].audio_sample, 5005);
    assert.ok(Math.abs(samples[2].gap + .05) < 1e-5);
    assert.ok(Math.abs(samples[2].nearest[2] - 1) < 1e-5);
    assert.ok(samples.every(r => !Number.isInteger(r.frame) || r.gap > .9));
    assert.ok(measure('tip.json').status > 0);
    assert.deepEqual(read('tip.json').samples, samples);
    for (const flags of [['--probe', 'Missing'], ['--radius', 'nan'], ['--substeps', '0']]) {
      assert.ok(measure('bad.json', ...flags).status > 0);
      assert.equal(existsSync(join(dir, 'bad.json')), false);
    }
    assert.deepEqual(readFileSync(join(dir, 'brush.blend')), saved);
  });

test('keeps contact independent from framing through camera motion and a cut',
  { skip: !haveBlender }, t => {
    const { dir, run } = fixture(t);
    const setup = run('--python-expr', [
      'import bpy as b, os',
      's=b.context.scene',
      's.render.resolution_x=128',
      's.render.resolution_y=64',
      'p=b.data.objects.new("Tip",None)',
      's.collection.objects.link(p)',
      'p.location=(0,.5,1.25)',
      'c=s.camera',
      'c.rotation_euler=(0,0,0)',
      'c.data.lens=c.data.sensor_width=36',
      'for frame,x in [(1,3),(2,0)]:',
      '    c.location=(x,0,5)',
      '    c.keyframe_insert("location",frame=frame)',
      's.timeline_markers.new("Move",frame=1).camera=c',
      'b.ops.object.camera_add(location=(0,0,5))',
      'o=b.context.object',
      'o.name="Insert"',
      'o.data.type="ORTHO"',
      'o.data.ortho_scale=8',
      'for frame,near,far in [(3,3.875,10),(4,.1,3.875)]:',
      '    o.data.clip_start=near',
      '    o.data.clip_end=far',
      '    o.data.keyframe_insert("clip_start",frame=frame)',
      '    o.data.keyframe_insert("clip_end",frame=frame)',
      's.timeline_markers.new("Cut",frame=3).camera=o',
      'b.ops.wm.save_as_mainfile(filepath=os.path.abspath("shot.blend"))',
    ].join('\n'));
    assert.equal(setup.status, 0, setup.stdout + setup.stderr);
    const measure = (out, ...flags) => {
      const result = run('shot.blend', '-P', contact, '--', '--out', out, '--surface', 'Cube',
        '--probe', 'Tip', '--radius', '.25', '--start', '1', '--end', '4', '--substeps', '2', ...flags);
      assert.equal(result.status, 0, result.stdout + result.stderr);
      return JSON.parse(readFileSync(join(dir, out), 'utf8'));
    };
    const original = measure('plain.json');
    const report = measure('project.json', '--project');
    assert.deepEqual(report.windows, [{ probe: 'Tip', first: 1, last: 4 }]);
    assert.deepEqual(report.closest, report.samples[0]);
    const [miss, moving, hit, , near, , far] = report.samples.map(row => row.projection);
    assert.equal(miss.camera, 'Camera');
    assert.deepEqual(miss.nearest, { x: -.25, y: .75, depth: 4, inside_frame: false });
    assert.equal(moving.nearest.x, .125);
    assert.deepEqual(hit.nearest, { x: .5, y: .75, depth: 4, inside_frame: true });
    assert.equal(near.camera, 'Insert');
    assert.deepEqual(near.nearest, { x: .5, y: .625, depth: 4, inside_frame: true });
    assert.deepEqual(near.center, { x: .5, y: .625, depth: 3.75, inside_frame: false });
    assert.equal(far.center.inside_frame, true);
    assert.equal(far.nearest.inside_frame, false);
    const plain = JSON.stringify(report, (key, value) => key === 'projection' ? undefined : value);
    assert.deepEqual(JSON.parse(plain), original);
  });

test('handles the camera origin and points behind it and rejects unsupported shot projections',
  { skip: !haveBlender }, t => {
    const { dir, run } = fixture(t);
    const setup = run('--python-expr', [
      'import bpy as b, os',
      's=b.context.scene',
      's.camera.location=(0,0,-2)',
      's.camera.rotation_euler=(0,0,0)',
      'b.ops.wm.save_as_mainfile(filepath=os.path.abspath("reverse.blend"))',
    ].join('\n'));
    assert.equal(setup.status, 0, setup.stdout + setup.stderr);
    const measure = (out, change, ...flags) => run('reverse.blend', '--python-expr',
      'import bpy; s=bpy.context.scene; ' + change, '-P', contact, '--', '--out', out,
      '--surface', 'Cube', '--start', '1', '--end', '1', '--project', ...flags);
    const result = measure('camera.json', '');
    assert.equal(result.status, 0, result.stdout + result.stderr);
    const { projection } = JSON.parse(readFileSync(join(dir, 'camera.json'), 'utf8')).closest;
    assert.deepEqual(projection.center, { x: null, y: null, depth: 0, inside_frame: false });
    assert.deepEqual(projection.nearest, { x: null, y: null, depth: -1, inside_frame: false });
    for (const [change, error] of [
      ['s.camera=None', /active camera/],
      ['s.camera.data.type="PANO"', /perspective or orthographic/],
      ['s.render.use_border=True', /render border/],
      ['s.render.use_multiview=True', /single view/],
    ]) {
      const bad = measure('bad.json', change, '--probe', 'Light');
      assert.ok(bad.status > 0, change);
      assert.match(bad.stdout + bad.stderr, error);
      assert.equal(existsSync(join(dir, 'bad.json')), false);
    }
  });
