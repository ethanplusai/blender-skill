import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const checker = fileURLToPath(new URL('../../skills/blender/scripts/check_movie.py', import.meta.url));
const hasMediaTools = ['ffmpeg', 'ffprobe'].every(tool => spawnSync(tool, ['-version']).status === 0);
const mediaTest = hasMediaTools ? test : test.skip;
const cycle = [25, 55, 85, 115, 145, 115, 85, 55];

function check(expectedStatus, ...args) {
  const result = spawnSync('python3', [checker, ...args], { encoding: 'utf8' });
  assert.equal(result.status, expectedStatus, result.stderr + result.stdout);
  return JSON.parse(result.stdout);
}

// Solid lossless frames make even a single repeated frame deterministic.
function fixture(t, levels = cycle, sound = null, codec = 'aac') {
  const dir = mkdtempSync(join(existsSync('/private/tmp') ? '/private/tmp' : tmpdir(), 'check-movie-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const path = join(dir, 'tiny movie.mov');
  const result = spawnSync('ffmpeg', [
    '-v', 'error', '-f', 'rawvideo', '-pixel_format', 'rgb24', '-video_size', '32x18',
    '-framerate', '8', '-i', 'pipe:0',
    ...(sound ? ['-f', 'lavfi', '-i', sound, '-c:a', codec] : []),
    '-c:v', 'png', '-threads:v', '1', path,
  ], { input: Buffer.concat(levels.map(v => Buffer.alloc(32 * 18 * 3, v))) });
  assert.equal(result.status, 0, result.stderr.toString());
  return path;
}

test('missing input produces a structured error', () => {
  const result = check(1, join(checker, 'missing.mov'));
  assert.match(result.errors[0], /Not a movie file/);
  assert.equal(result.video, null);
});

mediaTest('checks decoded frames and distinguishes expected-format errors from warnings', t => {
  const path = fixture(t);
  const { video, audio, warnings, errors } = check(0, path, '--size', '32x18', '--fps', '8/1', '--frames', '8');
  assert.equal(audio, null);
  assert.deepEqual(errors, []);
  assert.deepEqual(warnings, []);
  assert.equal(video.frames, 8);
  assert.equal(video.duration_seconds, 1);
  assert.equal('seam_mae' in video, false);
  const repeated = check(0, path, '--loop');
  assert.equal(repeated.video.seam_mae, 30);
  assert.equal(repeated.video.seam_ratio, 1);
  assert.deepEqual(video.repeated_runs, []);
  const wrong = check(1, path, '--size', '64x36', '--fps', '24', '--frames', '9');
  assert.equal(wrong.errors.length, 3);
});

mediaTest('a linear shot can finish with a different picture and sound', t => {
  const path = fixture(t, [0, 2, 4, 6, 8, 10, 12, 255], 'aevalsrc=t|-t:s=48000:d=1', 'pcm_s16le');
  const { video, audio, warnings } = check(0, path);
  assert.deepEqual(warnings, []);
  assert.equal('seam_ratio' in video, false);
  assert.equal('boundary_ratio' in audio, false);
  assert.equal(audio.channels, 2);
  assert.equal(audio.samples, 48000);
  assert.equal(audio.av_delta_seconds, 0);
  const loop = check(0, path, '--loop');
  assert.ok(loop.warnings.some(w => w.includes('visual change')));
  assert.ok(loop.warnings.some(w => w.includes('click')));
});

mediaTest('linear review catches frozen frames and a short track without assuming a loop', t => {
  const path = fixture(t, [0, 2, 4, 6, 8, 8, 8, 0], 'aevalsrc=t:s=48000:d=0.5', 'pcm_s16le');
  const { video, audio, warnings } = check(0, path);
  assert.deepEqual(video.repeated_runs, [{ first_frame: 5, last_frame: 7 }]);
  assert.equal(audio.av_delta_seconds, -0.5);
  assert.equal(warnings.length, 2);
  assert.ok(warnings.some(w => w.includes('frozen')));
  assert.ok(warnings.some(w => w.includes('timing')));
});

mediaTest('a hard cut and a three-frame hold prompt loop review without failing the movie', t => {
  const { video, warnings } = check(0, fixture(t, [0, 2, 4, 6, 8, 8, 8, 10, 12, 255]), '--loop');
  assert.deepEqual(video.repeated_runs, [{ first_frame: 5, last_frame: 7 }]);
  assert.ok(video.seam_ratio > 100);
  assert.ok(warnings.some(w => w.includes('visual change')));
  assert.ok(warnings.some(w => w.includes('frozen')));
});

mediaTest('a long intentional hold in the middle does not set the edge motion baseline', t => {
  const moving = Array.from({ length: 13 }, (_, i) => 2 * i);
  const path = fixture(t, [...moving, ...Array(50).fill(24), ...moving.map(v => v + 26)]);
  const { video } = check(0, path, '--loop');
  assert.equal(video.adjacent_mae, 2);
  assert.equal(video.seam_ratio, 25);
});

mediaTest('stationary frames have no defined motion ratio', t => {
  const { video, warnings } = check(0, fixture(t, [25, 25, 25]), '--loop');
  assert.equal(video.seam_ratio, null);
  assert.ok(warnings.some(w => w.includes('identical')));
});

mediaTest('decoded AAC excludes priming and partial end-block padding', t => {
  const path = fixture(t, cycle, 'sine=frequency=440:sample_rate=48000:duration=1');
  const { audio } = check(0, path);
  assert.equal(audio.samples, 48000);
  assert.equal(audio.duration_seconds, 1);
  assert.equal(audio.av_delta_seconds, 0);
  assert.equal('adjacent_step' in audio, false);
  assert.ok(check(0, path, '--loop').audio.adjacent_step > 0);
});

mediaTest('opposite stereo channels cannot hide a click or a short soundtrack', t => {
  const path = fixture(t, cycle, 'aevalsrc=t|-t:s=48000:d=0.5', 'pcm_s16le');
  const { audio, warnings } = check(0, path, '--loop');
  assert.equal(audio.channels, 2);
  assert.equal(audio.av_delta_seconds, -0.5);
  assert.ok(audio.boundary_step > 0.49);
  assert.ok(warnings.some(w => w.includes('click')));
  assert.ok(warnings.some(w => w.includes('timing')));
});
