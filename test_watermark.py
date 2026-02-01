import unittest
import tempfile
import shutil
import os

from PIL import Image
from watermark import compute_text_color, tile_watermark, add_text_watermark


def _make_image(width, height, rgb, path):
    """Create a solid-color PNG image."""
    img = Image.new('RGB', (width, height), rgb)
    img.save(path)
    return path


class TestComputeTextColor(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def test_dark_image_returns_white(self):
        img = Image.new('RGB', (100, 100), (20, 20, 20))
        result = compute_text_color(img)
        self.assertEqual(result[:3], (255, 255, 255))

    def test_bright_image_returns_grey(self):
        img = Image.new('RGB', (100, 100), (200, 200, 200))
        result = compute_text_color(img)
        self.assertEqual(result[:3], (128, 128, 128))

    def test_boundary_dark(self):
        img = Image.new('RGB', (100, 100), (80, 80, 80))
        result = compute_text_color(img)
        self.assertEqual(result[:3], (255, 255, 255))

    def test_boundary_bright(self):
        img = Image.new('RGB', (100, 100), (180, 180, 180))
        result = compute_text_color(img)
        self.assertEqual(result[:3], (128, 128, 128))

    def test_mixed_image_dark_mean(self):
        # Left half black, right half (100,100,100) → mean ≈ 50 < 128
        img = Image.new('RGB', (100, 100), (0, 0, 0))
        right_half = Image.new('RGB', (50, 100), (100, 100, 100))
        img.paste(right_half, (50, 0))
        result = compute_text_color(img)
        self.assertEqual(result[:3], (255, 255, 255))

    def test_opacity_parameter(self):
        img = Image.new('RGB', (100, 100), (20, 20, 20))
        result = compute_text_color(img, opacity=200)
        self.assertEqual(result[3], 200)

    def test_default_opacity(self):
        img = Image.new('RGB', (100, 100), (20, 20, 20))
        result = compute_text_color(img)
        self.assertEqual(result[3], 128)


class TestTileWatermarkAutoFontSize(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def _count_changed_pixels(self, img1_path, img2_path):
        img1 = Image.open(img1_path).convert('RGB')
        img2 = Image.open(img2_path).convert('RGB')
        count = 0
        for p1, p2 in zip(img1.getdata(), img2.getdata()):
            if p1 != p2:
                count += 1
        return count

    def test_higher_density_more_changes(self):
        input_path = _make_image(500, 500, (30, 30, 30),
                                 os.path.join(self.tmpdir, 'input.png'))
        out1 = os.path.join(self.tmpdir, 'out_d1.png')
        out2 = os.path.join(self.tmpdir, 'out_d2.png')
        tile_watermark(input_path, out1, text="WATERMARK", density=1.0, font_scale=0.4)
        tile_watermark(input_path, out2, text="WATERMARK", density=2.0, font_scale=0.4)
        changed1 = self._count_changed_pixels(input_path, out1)
        changed2 = self._count_changed_pixels(input_path, out2)
        self.assertGreater(changed2, changed1)

    def test_larger_font_scale_more_changes(self):
        input_path = _make_image(500, 500, (30, 30, 30),
                                 os.path.join(self.tmpdir, 'input.png'))
        out1 = os.path.join(self.tmpdir, 'out_fs02.png')
        out2 = os.path.join(self.tmpdir, 'out_fs06.png')
        tile_watermark(input_path, out1, text="TEST", density=1.0, font_scale=0.2)
        tile_watermark(input_path, out2, text="TEST", density=1.0, font_scale=0.6)
        changed1 = self._count_changed_pixels(input_path, out1)
        changed2 = self._count_changed_pixels(input_path, out2)
        self.assertGreater(changed2, changed1)

    def test_small_image_no_crash(self):
        input_path = _make_image(50, 50, (30, 30, 30),
                                 os.path.join(self.tmpdir, 'small.png'))
        output_path = os.path.join(self.tmpdir, 'small_out.png')
        tile_watermark(input_path, output_path, text="X", density=3.0, font_scale=0.4)
        self.assertTrue(os.path.exists(output_path))
        out_img = Image.open(output_path)
        self.assertEqual(out_img.size, (50, 50))


class TestTileWatermarkVisibility(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def _get_changed_pixels(self, input_path, output_path):
        img1 = Image.open(input_path).convert('RGB')
        img2 = Image.open(output_path).convert('RGB')
        changed = []
        for p1, p2 in zip(img1.getdata(), img2.getdata()):
            if p1 != p2:
                changed.append(p2)
        return changed

    def test_dark_image_has_changes(self):
        input_path = _make_image(400, 400, (20, 20, 20),
                                 os.path.join(self.tmpdir, 'dark.png'))
        output_path = os.path.join(self.tmpdir, 'dark_out.png')
        tile_watermark(input_path, output_path, text="WATERMARK", density=1.0)
        changed = self._get_changed_pixels(input_path, output_path)
        self.assertGreater(len(changed), 100)

    def test_bright_image_has_changes(self):
        input_path = _make_image(400, 400, (200, 200, 200),
                                 os.path.join(self.tmpdir, 'bright.png'))
        output_path = os.path.join(self.tmpdir, 'bright_out.png')
        tile_watermark(input_path, output_path, text="WATERMARK", density=1.0)
        changed = self._get_changed_pixels(input_path, output_path)
        self.assertGreater(len(changed), 100)

    def test_dark_image_changed_pixels_trend_white(self):
        input_path = _make_image(400, 400, (20, 20, 20),
                                 os.path.join(self.tmpdir, 'dark.png'))
        output_path = os.path.join(self.tmpdir, 'dark_out.png')
        tile_watermark(input_path, output_path, text="WATERMARK", density=1.0)
        changed = self._get_changed_pixels(input_path, output_path)
        self.assertGreater(len(changed), 0)
        avg_brightness = sum(sum(p) / 3 for p in changed) / len(changed)
        # White text on dark bg (20): core pixels ~138, anti-aliased edges pull avg down.
        # Threshold well above bg (20) and below grey-on-bright (~164).
        self.assertGreater(avg_brightness, 100)

    def test_bright_image_changed_pixels_trend_grey(self):
        input_path = _make_image(400, 400, (200, 200, 200),
                                 os.path.join(self.tmpdir, 'bright.png'))
        output_path = os.path.join(self.tmpdir, 'bright_out.png')
        tile_watermark(input_path, output_path, text="WATERMARK", density=1.0)
        changed = self._get_changed_pixels(input_path, output_path)
        self.assertGreater(len(changed), 0)
        avg_brightness = sum(sum(p) / 3 for p in changed) / len(changed)
        # Grey text (128) blended onto bright (200) → pulls average below 200
        self.assertLess(avg_brightness, 200)


class TestAddTextWatermarkAutoColor(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def _get_changed_pixels(self, input_path, output_path):
        img1 = Image.open(input_path).convert('RGB')
        img2 = Image.open(output_path).convert('RGB')
        changed = []
        for p1, p2 in zip(img1.getdata(), img2.getdata()):
            if p1 != p2:
                changed.append(p2)
        return changed

    def test_auto_color_dark_image_trends_white(self):
        input_path = _make_image(400, 400, (20, 20, 20),
                                 os.path.join(self.tmpdir, 'dark.png'))
        output_path = os.path.join(self.tmpdir, 'dark_out.png')
        add_text_watermark(input_path, output_path, "HELLO", auto_color=True)
        changed = self._get_changed_pixels(input_path, output_path)
        self.assertGreater(len(changed), 0)
        avg_brightness = sum(sum(p) / 3 for p in changed) / len(changed)
        # White on dark (20): anti-aliased edges pull avg below 128; 100 is robust.
        self.assertGreater(avg_brightness, 100)

    def test_auto_color_bright_image_trends_grey(self):
        input_path = _make_image(400, 400, (200, 200, 200),
                                 os.path.join(self.tmpdir, 'bright.png'))
        output_path = os.path.join(self.tmpdir, 'bright_out.png')
        add_text_watermark(input_path, output_path, "HELLO", auto_color=True)
        changed = self._get_changed_pixels(input_path, output_path)
        self.assertGreater(len(changed), 0)
        avg_brightness = sum(sum(p) / 3 for p in changed) / len(changed)
        self.assertLess(avg_brightness, 200)

    def test_auto_color_false_preserves_manual_color(self):
        input_path = _make_image(400, 400, (100, 100, 100),
                                 os.path.join(self.tmpdir, 'mid.png'))
        output_path = os.path.join(self.tmpdir, 'mid_out.png')
        add_text_watermark(input_path, output_path, "HELLO",
                           auto_color=False, color=(0, 255, 0))
        changed = self._get_changed_pixels(input_path, output_path)
        self.assertGreater(len(changed), 0)
        avg_r = sum(p[0] for p in changed) / len(changed)
        avg_g = sum(p[1] for p in changed) / len(changed)
        avg_b = sum(p[2] for p in changed) / len(changed)
        self.assertGreater(avg_g, avg_r)
        self.assertGreater(avg_g, avg_b)


if __name__ == '__main__':
    unittest.main()
