"""Annotations use the validated camera/overlay metadata at native size."""

import unittest
from pathlib import Path
import tempfile

from raster import Canvas, read_png, write_png
from responsive import solve_profiles, validate_views
from test_responsive import study
from annotate import annotate_profile, composition_sheet


class AnnotationTests(unittest.TestCase):
    def test_metadata_rectangles_drive_annotation_without_mutating_clean_pixels(self):
        data = study()
        profile = data['profiles']['portrait']
        pixels = bytes([80, 80, 80, 255]) * (390 * 844)
        image = annotate_profile(data, 'portrait', pixels)
        self.assertEqual(len(image.pixels), len(pixels))
        self.assertEqual(pixels[:4], bytes([80, 80, 80, 255]))
        x, y = round(.05 * 390), round(.045 * 844)
        index = (y * 390 + x) * 4
        self.assertNotEqual(image.pixels[index:index+4], pixels[index:index+4])
        # The centre of a vessel remains untouched by a UI annotation.
        bounds = validate_views(data)['portrait']['cup']['rect']
        x, y = round((bounds[0] + bounds[2])/2), round((bounds[1] + bounds[3])/2)
        index = (y * 390 + x) * 4
        self.assertEqual(image.pixels[index:index+4], pixels[index:index+4])

    def test_paired_sheet_preserves_native_pixels_without_resampling(self):
        data = {'profiles': {'desktop': {'size': [20, 12]}, 'portrait': {'size': [12, 20]}}}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, color in (('desktop', [50, 70, 90, 255]), ('portrait', [70, 90, 50, 255])):
                w, h = data['profiles'][name]['size']
                write_png(root / f'{name}-{w}x{h}.png', w, h, bytes(color) * (w*h))
            composition_sheet(data, root)
            width, height, pixels = read_png(root / 'composition-contact-sheet.png')
            self.assertEqual((width, height), (1902, 1024))
            for x, color in ((24, [50, 70, 90, 255]), (1488, [70, 90, 50, 255])):
                index = (44 * width + x) * 4
                self.assertEqual(pixels[index:index+4], bytes(color))
