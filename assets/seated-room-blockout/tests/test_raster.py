"""PNG data integrity and annotation primitives without external libraries."""

from pathlib import Path
import struct
import tempfile
import unittest
import zlib

from study_contract import StudyError
from raster import read_png, write_png, Canvas


def png_chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))


class RasterTests(unittest.TestCase):
    def test_png_roundtrip_and_corruption(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'test.png'
            pixels = bytes([10, 30, 200, 255] * 6)
            write_png(p, 3, 2, pixels)
            self.assertEqual(read_png(p), (3, 2, pixels))
            bad = bytearray(p.read_bytes())
            bad[-6] ^= 1
            p.write_bytes(bad)
            with self.assertRaises(StudyError):
                read_png(p)

    def test_all_png_filters_rgb_and_rgba(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'filters.png'
            for channels in (3, 4):
                # Hand-calculated scanlines for five equal nonblack decoded rows.
                rows = ([10,20,30,40,50,60], [10,20,30,30,30,30], [0]*6,
                        [5,10,15,15,15,15], [0]*6) if channels == 3 else (
                        [10,20,30,255,40,50,60,255], [10,20,30,255,30,30,30,0], [0]*8,
                        [5,10,15,128,15,15,15,0], [0]*8)
                raw = b''.join(bytes([mode]) + bytes(row) for mode, row in enumerate(rows))
                p.write_bytes(b'\x89PNG\r\n\x1a\n' + png_chunk(b'IHDR', struct.pack('>IIBBBBB', 2, 5, 8, 2 if channels == 3 else 6, 0, 0, 0))
                              + png_chunk(b'IDAT', zlib.compress(raw)) + png_chunk(b'IEND', b''))
                w, h, pixels = read_png(p)
                self.assertEqual((w, h), (2, 5))
                self.assertEqual(len(pixels), 40)
                self.assertEqual(pixels, bytes([10,20,30,255,40,50,60,255]) * 5)

    def test_canvas_blit_lines_and_text_change_expected_pixels(self):
        c = Canvas(50, 30, (0, 0, 0, 255))
        c.line(0, 0, 49, 29, (255, 0, 0, 255))
        c.text(3, 3, 'TEA 2', (0, 255, 0, 255), 1)
        c.blit(49, 29, 1, 1, bytes([0, 0, 255, 255]))
        self.assertEqual(c.pixels[-4:], bytes([0, 0, 255, 255]))
        self.assertGreater(sum(c.pixels[i] > 0 for i in range(1, len(c.pixels), 4)), 20)
