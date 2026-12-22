"""Exercise the review-sheet command with local, synthetic images."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

SCRIPT = Path(__file__).resolve().parents[2] / "skills/blender/scripts/proof_sheet.py"


def run(*args):
    return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)


@pytest.fixture
def pair(tmp_path):
    target, actual = tmp_path / "target.png", tmp_path / "actual.png"
    for path, size, base, detail in [(target, (160, 80), "red", "blue"),
                                     (actual, (60, 120), "lime", "yellow")]:
        img = Image.new("RGB", size, base)
        img.paste(detail, (size[0] // 2, size[1] // 2, *size))
        img.save(path)
    return target, actual


@pytest.fixture
def revision(pair, tmp_path):
    candidate = tmp_path / "candidate.png"
    image = Image.new("RGB", (80, 80), (24, 36, 48))
    image.paste((51, 62, 73), (40, 40, 80, 80))
    image.save(candidate)
    return *pair, candidate


def test_native_aspect_and_transparency(pair, tmp_path):
    target, actual = pair
    transparent = Image.new("RGBA", (60, 120), (0, 255, 0, 0))
    transparent.paste("lime", (0, 0, 30, 120))
    transparent.save(actual)
    out = tmp_path / "review" / "sheet.png"
    result = run("--pair", "Visor", target, actual, "--out", out)
    assert result.returncode == 0, result.stderr
    with Image.open(out) as sheet:
        w, h = sheet.size
        assert sheet.format == "PNG"
        assert sheet.getpixel((w // 4, h // 2)) == (255, 0, 0)
        assert sheet.getpixel((3 * w // 4 - 40, h // 2)) == (0, 255, 0)
        # The portrait stays narrow. Transparency shows the same dark surround as the bars.
        dark = sheet.getpixel((3 * w // 4 - 150, h // 2))
        assert max(dark) < 40
        assert sheet.getpixel((3 * w // 4 + 40, h // 2)) == dark


def test_shared_crop_preserves_pair_and_column_order(pair, tmp_path):
    target, actual = pair
    out = tmp_path / "review.png"
    result = run("--pair", "First shot", target, actual, "--pair", "Other shot", actual, target,
                 "--crop", ".5,.5,.5,.5", "--out", out)
    assert result.returncode == 0, result.stderr
    with Image.open(out) as sheet:
        w, h = sheet.size
        blue, yellow = (0, 0, 255), (255, 255, 0)
        assert [sheet.getpixel((w * i // 8, h // 4)) for i in (5, 7)] == [blue, yellow]
        assert [sheet.getpixel((w * i // 8, h * 3 // 4)) for i in (5, 7)] == [yellow, blue]
        assert sheet.getpixel((w // 8 - 30, h // 4)) == (255, 0, 0)


@pytest.mark.parametrize("blind, detail_only", [(False, False), (True, False), (True, True)])
def test_revision_stacks_matching_details_under_each_case(revision, tmp_path, blind, detail_only):
    target, previous, candidate = revision
    out = tmp_path / "review.png"
    key = tmp_path / "key.json"
    options = ["--blind-key", key] if blind else []
    if detail_only:
        options.append("--detail-only")
    result = run("--revision", "First", target, previous, candidate,
                 "--revision", "Second", target, candidate, previous,
                 "--crop", ".5,.5,.5,.5", *options, "--out", out)
    assert result.returncode == 0, result.stderr
    order = {"A": "previous", "B": "candidate"}
    if blind:
        mapping = json.loads(key.read_text())
        assert mapping in (order, {"A": "candidate", "B": "previous"})
        order = mapping
    with Image.open(out) as sheet:
        w, h = sheet.size
        assert w == 3 * 640 + 4 * 16
        red, green, dark = (255, 0, 0), (0, 255, 0), (24, 36, 48)
        blue, yellow, light = (0, 0, 255), (255, 255, 0), (51, 62, 73)
        rows = [[red, green, dark], [blue, yellow, light],
                [red, dark, green], [blue, light, yellow]]
        if detail_only:
            rows = rows[1::2]
        # Sample just left of each panel center, outside the lower-right detail.
        for i, expected in enumerate(rows):
            if order["A"] == "candidate":
                expected = [expected[0], expected[2], expected[1]]
            y = (2 * i + 1) * h // (2 * len(rows))
            assert [sheet.getpixel((w * j // 6 - 30, y)) for j in (1, 3, 5)] == expected


@pytest.mark.parametrize("existing", ["review.png", "key.json"])
def test_blind_revision_requires_two_new_files(revision, tmp_path, existing):
    out, key = tmp_path / "review.png", tmp_path / "key.json"
    saved = tmp_path / existing
    saved.write_bytes(b"original")
    result = run("--revision", "Visor", *revision, "--blind-key", key, "--out", out)
    assert result.returncode == 2
    assert saved.read_bytes() == b"original"
    assert not (key if saved == out else out).exists()


def test_blind_key_write_failure_removes_unusable_sheet(revision, tmp_path):
    out = tmp_path / "review" / "sheet.png"
    blocked = tmp_path / "blocked"
    blocked.write_text("existing file")
    result = run("--revision", "Visor", *revision, "--out", out,
                 "--blind-key", blocked / "key.json")
    assert result.returncode == 2
    assert not out.exists()
    assert blocked.read_text() == "existing file"


def test_invalid_blind_revision_leaves_no_files(revision, tmp_path):
    out = tmp_path / "review.png"
    for args, key in [
        (("--pair", "Visor", *revision[:2]), tmp_path / "key.json"),
        (("--revision", "Visor", *revision), tmp_path / "key.txt"),
        (("--revision", "Visor", *revision[:2], tmp_path / "missing.png"), tmp_path / "key.json"),
    ]:
        result = run(*args, "--blind-key", key, "--out", out)
        assert result.returncode == 2
        assert not out.exists() and not key.exists()


@pytest.mark.parametrize("options, expected", [
    ([], [(255, 0, 0), (0, 255, 0), (24, 36, 48)]),
    (["--crop", ".5,.5,.5,.5", "--detail-only"], [(0, 0, 255), (255, 255, 0), (51, 62, 73)]),
])
def test_revision_single_row_preserves_colors_and_order(revision, tmp_path, options, expected):
    out = tmp_path / "review.png"
    result = run("--revision", "Visor", *revision, *options, "--out", out)
    assert result.returncode == 0, result.stderr
    with Image.open(out) as sheet:
        w, h = sheet.size
        assert (w, h) == (3 * 640 + 4 * 16, 2 * 42 + 360 + 16)
        assert [sheet.getpixel((w * j // 6 - 30, h // 2)) for j in (1, 3, 5)] == expected


def test_revision_and_pair_are_exclusive(revision, tmp_path):
    out = tmp_path / "result.png"
    result = run("--revision", "Visor", *revision, "--pair", "First", *revision[:2], "--out", out)
    assert result.returncode == 2
    assert "--revision" in result.stderr and "--pair" in result.stderr
    assert not out.exists()


def test_revision_validates_each_label_and_candidate(revision, tmp_path):
    out = tmp_path / "result.png"
    first = ["--revision", "First", *revision]
    result = run(*first, "--revision", "Two\nlines", *revision, "--out", out)
    assert result.returncode == 2 and "single-line label" in result.stderr
    assert not out.exists()
    result = run(*first, "--revision", "Second", *revision[:2], tmp_path / "missing.png", "--out", out)
    assert result.returncode == 2 and "missing.png" in result.stderr
    assert not out.exists()


def test_detail_only_requires_revision_and_crop(revision, tmp_path):
    out = tmp_path / "result.png"
    for args in [("--revision", "Visor", *revision),
                 ("--pair", "Visor", *revision[:2], "--crop", ".5,.5,.5,.5")]:
        result = run(*args, "--detail-only", "--out", out)
        assert result.returncode == 2
        assert "--detail-only requires" in result.stderr
        assert not out.exists()


@pytest.mark.parametrize("crop", ["0,0,.8", "nan,0,1,1", "0,0,1,0", ".8,.8,.3,.1"])
def test_invalid_crop_creates_no_output(pair, tmp_path, crop):
    out = tmp_path / "result.png"
    result = run("--pair", "Detail", *pair, "--crop", crop, "--out", out)
    assert result.returncode == 2
    assert "--crop" in result.stderr
    assert not out.exists()


def test_refuses_overwriting_input_and_reports_unreadable_image(pair, tmp_path):
    original = pair[0].read_bytes()
    result = run("--pair", "Detail", *pair, "--out", pair[0])
    assert result.returncode == 2 and "overwrite" in result.stderr
    assert pair[0].read_bytes() == original
    broken, out = tmp_path / "broken.png", tmp_path / "sheet.png"
    broken.write_bytes(b"bad image")
    result = run("--pair", "Detail", pair[0], broken, "--out", out)
    assert result.returncode == 2 and broken.name in result.stderr
    assert not out.exists()
