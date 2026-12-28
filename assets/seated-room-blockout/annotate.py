"""Generate static study annotations directly from physical layout metadata."""

from raster import Canvas, read_png, write_png
from responsive import overlay_pixels, project_point


COLORS = {'entry': (255, 229, 174, 255), 'guidance': (255, 229, 174, 255),
          'controls': (255, 229, 174, 255), 'caddyLid': (70, 210, 245, 255),
          'kyusuLid': (70, 210, 245, 255), 'scoopHome': (150, 245, 150, 255),
          'drainage': (255, 120, 100, 255), 'scoopTravel': (210, 180, 255, 255)}


def outline(canvas, points, color):
    for first, second in zip(points, points[1:] + points[:1]):
        canvas.line(*first[:2], *second[:2], color)


def annotate_profile(data, name, pixels):
    profile = data['profiles'][name]
    width, height = profile['size']
    canvas = Canvas(width, height, (0, 0, 0, 255))
    canvas.blit(0, 0, width, height, pixels)
    for key, item in data['overlays'][name].items():
        x, y, right, bottom = [round(v) for v in overlay_pixels(item, profile['size'])]
        color = COLORS[key]
        outline(canvas, [[x, y], [right, y], [right, bottom], [x, bottom]], color)
        for i, copy in enumerate(item['copy']):
            canvas.text(x+4, y+5+i*18, copy, color)
        if key == 'entry':
            canvas.text(x+4, bottom-18, 'ENTRY ONLY', color)
        elif key == 'guidance':
            canvas.text(x+4, bottom-18, 'ACTIVE ONLY', color)
    for name in ('caddyLid', 'kyusuLid', 'scoopHome', 'drainage', 'scoopTravel'):
        reservation = data['reservations'][name]
        z = reservation.get('height', .758)
        if name == 'scoopTravel':
            z = reservation['heightRange'][1]
        points = [project_point([*point, z], profile) for point in reservation['polygon']]
        outline(canvas, points, COLORS[name])
    # Arrow indicates provisional window-to-service illumination, not a final light verdict.
    key = data['room']['lights'][0]['location']
    target = [key[i] + data['room']['provisionalKeyDirection'][i] for i in range(3)]
    a, b = project_point(key, profile), project_point(target, profile)
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = max(1, (dx*dx + dy*dy)**.5)
    start = [width*.075, height*.26]
    end = [start[0]+dx/length*width*.17, start[1]+dy/length*width*.17]
    canvas.line(*start, *end, (255, 229, 174, 255))
    canvas.line(*end, end[0]-10, end[1]-1, (255, 229, 174, 255))
    canvas.line(*end, end[0]-3, end[1]-10, (255, 229, 174, 255))
    canvas.text(int(start[0]), int(start[1])-18, 'WINDOW LIGHT', (255, 229, 174, 255))
    return canvas


def composition_sheet(data, directory):
    """Paired native-size panels; authoritative images are not resampled."""
    sheet = Canvas(1902, 1024, (28, 31, 30, 255))
    for name, x, label in (('desktop', 24, 'DESKTOP 1440X900'), ('portrait', 1488, 'PORTRAIT 390X844')):
        width, height = data['profiles'][name]['size']
        _, _, pixels = read_png(directory / f'{name}-{width}x{height}.png')
        sheet.blit(x, 44, width, height, pixels)
        sheet.text(x, 15, label, (245, 235, 210, 255))
    sheet.text(24, 960, 'STATIC STUDY - ENTRY AND ACTIVE RESERVATIONS SHOWN TOGETHER FOR REVIEW ONLY', (245, 235, 210, 255))
    sheet.text(24, 982, 'CYAN LID RESTS / GREEN SCOOP HOME / RED DRAINAGE / PURPLE TRAVEL CANDIDATE - MOTION UNVALIDATED', (245, 235, 210, 255))
    sheet.text(24, 1004, f'LAYOUT REVISION {data.get("layoutRevision", 3)} / PHYSICAL METRES / RUNTIME NOT CALIBRATED / FINAL LIGHTING AND POSES PENDING', (245, 235, 210, 255))
    write_png(directory / 'composition-contact-sheet.png', sheet.width, sheet.height, sheet.pixels)
