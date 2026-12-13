"""Small PNG and bitmap annotation boundary; no third-party dependencies."""

import struct
import zlib

from study_contract import StudyError, require


SIGNATURE = b'\x89PNG\r\n\x1a\n'


def chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))


def read_png(path):
    raw = path.read_bytes()
    require(raw.startswith(SIGNATURE), f'{path}: invalid PNG signature')
    pos, compressed, header, ended = 8, bytearray(), None, False
    while pos + 12 <= len(raw):
        length = struct.unpack('>I', raw[pos:pos+4])[0]
        kind, payload = raw[pos+4:pos+8], raw[pos+8:pos+8+length]
        end = pos + 12 + length
        require(end <= len(raw), f'{path}: truncated PNG chunk')
        crc = struct.unpack('>I', raw[end-4:end])[0]
        require(crc == zlib.crc32(kind + payload), f'{path}: PNG checksum mismatch')
        if kind == b'IHDR':
            require(len(payload) == 13, 'PNG: invalid header')
            header = struct.unpack('>IIBBBBB', payload)
        elif kind == b'IDAT':
            compressed.extend(payload)
        elif kind == b'IEND':
            ended = True
            break
        pos = end
    require(header and ended, f'{path}: incomplete PNG')
    width, height, depth, color, compression, filtering, interlace = header
    require(width > 0 and height > 0 and width * height <= 20_000_000 and depth == 8
            and color in (2, 6) and compression == filtering == interlace == 0,
            'PNG: expected noninterlaced RGB/RGBA 8-bit image')
    channels = 3 if color == 2 else 4
    stride = width * channels
    try:
        decoded = zlib.decompress(compressed)
    except zlib.error as error:
        raise StudyError(f'PNG decompression: {error}') from error
    require(len(decoded) == (stride + 1) * height, 'PNG: wrong decoded byte count')
    pixels, prior = bytearray(), bytearray(stride)
    for y in range(height):
        offset = y * (stride + 1)
        mode = decoded[offset]
        require(mode in range(5), 'PNG: invalid scanline filter')
        row = bytearray(decoded[offset+1:offset+1+stride])
        for i in range(stride):
            left = row[i-channels] if i >= channels else 0
            up = prior[i]
            diagonal = prior[i-channels] if i >= channels else 0
            if mode == 1:
                predictor = left
            elif mode == 2:
                predictor = up
            elif mode == 3:
                predictor = (left + up) // 2
            elif mode == 4:
                estimate = left + up - diagonal
                distances = [abs(estimate - v) for v in (left, up, diagonal)]
                predictor = (left, up, diagonal)[distances.index(min(distances))]
            else:
                predictor = 0
            row[i] = (row[i] + predictor) % 256
        if channels == 4:
            pixels.extend(row)
        else:
            for i in range(0, len(row), 3):
                pixels.extend(row[i:i+3] + b'\xff')
        prior = row
    return width, height, bytes(pixels)


def write_png(path, width, height, pixels):
    require(width > 0 and height > 0 and len(pixels) == width * height * 4, 'PNG: incorrect pixel buffer')
    scanlines = b''.join(b'\x00' + pixels[y*width*4:(y+1)*width*4] for y in range(height))
    raw = SIGNATURE + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0))
    raw += chunk(b'IDAT', zlib.compress(scanlines)) + chunk(b'IEND', b'')
    with path.open('xb') as stream:
        stream.write(raw)


# Five-column, seven-row uppercase annotation glyphs; no font dependency.
GLYPHS = {
    'A': '14 17 17 31 17 17 17', 'B': '30 17 17 30 17 17 30', 'C': '14 17 16 16 16 17 14',
    'D': '30 17 17 17 17 17 30', 'E': '31 16 16 30 16 16 31', 'F': '31 16 16 30 16 16 16',
    'G': '14 17 16 23 17 17 15', 'H': '17 17 17 31 17 17 17', 'I': '14 4 4 4 4 4 14',
    'J': '7 2 2 2 2 18 12', 'K': '17 18 20 24 20 18 17', 'L': '16 16 16 16 16 16 31',
    'M': '17 27 21 21 17 17 17', 'N': '17 25 21 19 17 17 17', 'O': '14 17 17 17 17 17 14',
    'P': '30 17 17 30 16 16 16', 'Q': '14 17 17 17 21 18 13', 'R': '30 17 17 30 20 18 17',
    'S': '15 16 16 14 1 1 30', 'T': '31 4 4 4 4 4 4', 'U': '17 17 17 17 17 17 14',
    'V': '17 17 17 17 17 10 4', 'W': '17 17 17 21 21 21 10', 'X': '17 17 10 4 10 17 17',
    'Y': '17 17 10 4 4 4 4', 'Z': '31 1 2 4 8 16 31',
    '0': '14 17 19 21 25 17 14', '1': '4 12 4 4 4 4 14', '2': '14 17 1 2 4 8 31',
    '3': '30 1 1 14 1 1 30', '4': '2 6 10 18 31 2 2', '5': '31 16 16 30 1 1 30',
    '6': '14 16 16 30 17 17 14', '7': '31 1 2 4 8 8 8', '8': '14 17 17 14 17 17 14',
    '9': '14 17 17 15 1 1 14', '-': '0 0 0 31 0 0 0', '.': '0 0 0 0 0 6 6',
    ':': '0 6 6 0 6 6 0', '/': '1 2 2 4 8 8 16', ' ': '0 0 0 0 0 0 0',
}


class Canvas:
    def __init__(self, width, height, color):
        self.width, self.height = width, height
        self.pixels = bytearray(bytes(color) * (width * height))

    def pixel(self, x, y, color):
        x, y = int(x), int(y)
        if 0 <= x < self.width and 0 <= y < self.height:
            index = (y * self.width + x) * 4
            self.pixels[index:index+4] = bytes(color)

    def line(self, x0, y0, x1, y1, color):
        steps = max(1, int(max(abs(x1-x0), abs(y1-y0))))
        for step in range(steps + 1):
            self.pixel(round(x0 + (x1-x0)*step/steps), round(y0 + (y1-y0)*step/steps), color)

    def text(self, x, y, text, color, scale=2):
        for char in text.upper():
            glyph = [int(v) for v in GLYPHS.get(char, GLYPHS[' ']).split()]
            for row, bits in enumerate(glyph):
                for column in range(5):
                    if bits & (1 << (4 - column)):
                        for dx in range(scale):
                            for dy in range(scale):
                                self.pixel(x+column*scale+dx, y+row*scale+dy, color)
            x += 6 * scale

    def blit(self, x, y, width, height, pixels):
        require(x >= 0 and y >= 0 and x+width <= self.width and y+height <= self.height,
                'annotation blit outside canvas')
        for row in range(height):
            index = ((y+row)*self.width + x) * 4
            self.pixels[index:index+width*4] = pixels[row*width*4:(row+1)*width*4]
