"""
Animasi 2D: Jam Pasir (Hourglass)
UTS Grafika Komputer - Python + Pygame

Kontrol:
  SPASI      : jeda / lanjut
  PANAH ATAS : naikkan FPS      PANAH BAWAH : turunkan FPS
  R          : reset            ESC         : keluar

Materi yang dipakai:
  a. Sistem koordinat   -> semua bentuk didefinisikan sebagai titik (x, y)
  b. Bresenham          -> garis kontur pasir, aliran pasir, jarum jam
  c. Midpoint Circle    -> lingkaran dial timer & percikan
     Poligon            -> ruang kaca, tumpukan pasir
  d. Transformasi 2D    -> translasi, rotasi, scaling, refleksi (matriks 3x3)
  e. Animasi            -> FPS, timeline (run -> pause -> flip -> ulang)
  f. Imported assets    -> PNG di folder assets/
  g. Layering / Z-order -> lihat urutan di Hourglass.draw()
"""
import math
import os
import sys

import pygame

# ----------------------------------------------------------------- KONFIGURASI
WIDTH, HEIGHT = 800, 600
CENTER = (400, 278)       # pusat jam pasir di layar
TABLE_Y = 470             # permukaan meja (juga sumbu refleksi)
BASE_SCALE = 0.8          # frame asli 300x500 -> 240x400
RUN_TIME = 8.0            # detik pasir mengalir
PAUSE_TIME = 0.6          # jeda sebelum dibalik
FLIP_TIME = 1.6           # durasi pembalikan

SAND = (235, 200, 110)
SAND_EDGE = (180, 140, 55)
DIAL_COLOR = (240, 230, 200)

ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


# ----------------------------------------------------- (b) ALGORITMA BRESENHAM
def bresenham(surface, p0, p1, color):
    x0, y0 = int(p0[0]), int(p0[1])
    x1, y1 = int(p1[0]), int(p1[1])
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    w, h = surface.get_size()
    while True:
        if 0 <= x0 < w and 0 <= y0 < h:
            surface.set_at((x0, y0), color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


# ------------------------------------------------ (c) ALGORITMA MIDPOINT CIRCLE
def midpoint_circle(surface, cx, cy, r, color):
    x, y = 0, r
    d = 1 - r
    w, h = surface.get_size()

    def plot8(x, y):
        for px, py in ((cx + x, cy + y), (cx - x, cy + y), (cx + x, cy - y),
                       (cx - x, cy - y), (cx + y, cy + x), (cx - y, cy + x),
                       (cx + y, cy - x), (cx - y, cy - x)):
            if 0 <= px < w and 0 <= py < h:
                surface.set_at((px, py), color)

    while x <= y:
        plot8(x, y)
        if d < 0:
            d += 2 * x + 3
        else:
            d += 2 * (x - y) + 5
            y -= 1
        x += 1


# ------------------------------------------- (d) TRANSFORMASI 2D (MATRIKS 3x3)
def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)]
            for i in range(3)]


def translation(tx, ty):
    return [[1, 0, tx], [0, 1, ty], [0, 0, 1]]


def rotation(deg):  # searah jarum jam di layar (sumbu y ke bawah)
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def scaling(sx, sy=None):
    sy = sx if sy is None else sy
    return [[sx, 0, 0], [0, sy, 0], [0, 0, 1]]


def reflection_y(axis_y):  # cermin terhadap garis horizontal y = axis_y
    return [[1, 0, 0], [0, -1, 2 * axis_y], [0, 0, 1]]


def transform(m, points):
    return [(m[0][0] * x + m[0][1] * y + m[0][2],
             m[1][0] * x + m[1][1] * y + m[1][2]) for x, y in points]


# ------------------------------------------------ GEOMETRI KACA (KOORD. LOKAL)
# Titik (0,0) = pusat jam pasir. y negatif = atas.
def half_width(y):
    a = abs(y)
    if a >= 160:
        return 110
    if a <= 15:
        return 15
    return 15 + 95 * (a - 15) / 145


def glass_region(y0, y1, margin=6):
    """Poligon bagian dalam kaca antara y0 dan y1 (y0 < y1)."""
    ys = [y0] + [b for b in (-160, -15, 15, 160) if y0 < b < y1] + [y1]
    left = [(-(half_width(y) - margin), y) for y in ys]
    right = [((half_width(y) - margin), y) for y in reversed(ys)]
    return left + right


def mound(h):
    """Tumpukan pasir di ruang bawah (trapesium)."""
    return [(-104, 205), (104, 205), (8, 205 - h), (-8, 205 - h)]


# -------------------------------------------------------------------- ASET
def load_assets():
    def img(name, alpha=True):
        path = os.path.join(ASSET_DIR, name)
        if not os.path.exists(path):
            sys.exit(f"Aset tidak ditemukan: {path}\n"
                     f"Pastikan folder 'assets' ada di samping main.py")
        s = pygame.image.load(path)
        return s.convert_alpha() if alpha else s.convert()

    return {
        "bg": img("background.png", alpha=False),
        "table": img("table.png"),
        "frame": img("hourglass_frame.png"),
        "grain": pygame.transform.smoothscale(img("sand_grain.png"), (9, 9)),
        "wood": img("wood_texture.png", alpha=False),
    }


def wood_panel(wood, w, h):
    panel = pygame.Surface((w, h))
    for x in range(0, w, wood.get_width()):
        for y in range(0, h, wood.get_height()):
            panel.blit(wood, (x, y))
    pygame.draw.rect(panel, (60, 38, 22), panel.get_rect(), 3)
    return panel


# --------------------------------------------------------------- OBJEK UTAMA
class Hourglass:
    def __init__(self, assets):
        self.a = assets
        self.font = pygame.font.Font(None, 26)
        self.panel = wood_panel(assets["wood"], 250, 96)
        self.overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.reset()

    def reset(self):
        self.state = "run"   # run -> pause -> flip -> run ...
        self.t = 0.0
        self.flips = 0

    # ---- (e) timeline animasi
    def update(self, dt):
        self.t += dt
        if self.state == "run" and self.t >= RUN_TIME:
            self.state, self.t = "pause", 0.0
        elif self.state == "pause" and self.t >= PAUSE_TIME:
            self.state, self.t = "flip", 0.0
        elif self.state == "flip" and self.t >= FLIP_TIME:
            self.state, self.t = "run", 0.0   # pasir kini ada di atas
            self.flips += 1

    # nilai transformasi untuk frame saat ini
    def pose(self):
        """Mengembalikan (sudut, lift, skala, progres_pasir, progres_flip)."""
        if self.state == "run":
            return 0, 0, 1, self.t / RUN_TIME, 0
        if self.state == "pause":
            return 0, 0, 1, 1, 0
        u = min(self.t / FLIP_TIME, 1)
        ease = u * u * (3 - 2 * u)
        angle = 180 * ease                      # rotasi
        lift = -60 * math.sin(math.pi * u)      # translasi (diangkat)
        scale = 1 + 0.12 * math.sin(math.pi * u)  # scaling (membesar sesaat)
        return angle, lift, scale, 1, ease

    # poligon pasir (koordinat lokal) + garis aliran
    def sand_shapes(self, p, ease):
        polys, stream = [], None
        if self.state == "flip":
            # pasir "mengisi" ruang yang kini menjadi bagian atas
            polys.append(glass_region(205 - 190 * ease, 205))
            if ease < 1:
                polys.append(mound(150 * (1 - ease)))
            return polys, stream
        level = -205 + 190 * p
        if level < -16:
            polys.append(glass_region(level, -15))
        h = 150 * p
        if h > 2:
            polys.append(mound(h))
        if self.state == "run" and 0 < p < 0.995:
            stream = (-15, 205 - h)
        return polys, stream

    # ---- (g) Z-order: digambar dari belakang ke depan
    def draw(self, screen, target_fps, real_fps, paused):
        angle, lift, scale, p, ease = self.pose()

        # matriks utama: T * R * S  (translasi, rotasi, scaling)
        m = mat_mul(translation(CENTER[0], CENTER[1] + lift),
                    mat_mul(rotation(angle), scaling(BASE_SCALE * scale)))
        m_ref = mat_mul(reflection_y(TABLE_Y), m)   # refleksi di meja

        polys, stream = self.sand_shapes(p, ease)

        # layer 1: latar
        screen.blit(self.a["bg"], (0, 0))
        # layer 2: meja
        screen.blit(self.a["table"], (0, TABLE_Y))

        # layer 3: bayangan/refleksi di permukaan meja
        self.overlay.fill((0, 0, 0, 0))
        for poly in polys:
            pygame.draw.polygon(self.overlay, (*SAND, 90), transform(m_ref, poly))
        rot = pygame.transform.rotozoom(self.a["frame"], -angle, BASE_SCALE * scale)
        cx, cy = CENTER[0], CENTER[1] + lift
        refl = pygame.transform.flip(rot, False, True)
        refl.set_alpha(70)
        screen.set_clip(pygame.Rect(0, TABLE_Y, WIDTH, HEIGHT - TABLE_Y))
        screen.blit(self.overlay, (0, 0))
        screen.blit(refl, refl.get_rect(center=(cx, 2 * TABLE_Y - cy)))
        screen.set_clip(None)

        # layer 4: pasir (isi poligon + kontur Bresenham)
        for poly in polys:
            pts = transform(m, poly)
            pygame.draw.polygon(screen, SAND, pts)
            for i in range(len(pts)):
                bresenham(screen, pts[i], pts[(i + 1) % len(pts)], SAND_EDGE)

        # layer 5: aliran pasir (garis Bresenham + butiran PNG yang translasi turun)
        if stream:
            y_start, y_end = stream
            a, b = transform(m, [(0, y_start), (0, y_end)])
            bresenham(screen, a, b, SAND)
            span = y_end - y_start
            n = 14
            for i in range(n):
                y = y_start + (self.t * 150 + i * span / n) % span
                x = ((i * 37) % 5) - 2
                gx, gy = transform(m, [(x, y)])[0]
                screen.blit(self.a["grain"], self.a["grain"].get_rect(center=(gx, gy)))
            # percikan kecil (Midpoint Circle) saat pasir menumbuk tumpukan
            hit = transform(m, [(0, y_end)])[0]
            midpoint_circle(screen, int(hit[0]), int(hit[1]) - 2, 4 + int(self.t * 6) % 4, SAND_EDGE)

        # layer 6: bingkai kaca (paling depan agar pasir tampak di dalam kaca)
        screen.blit(rot, rot.get_rect(center=(cx, cy)))

        # layer 7: HUD
        self.draw_hud(screen, target_fps, real_fps, paused, p)

    def draw_hud(self, screen, target_fps, real_fps, paused, p):
        screen.blit(self.panel, (15, 15))
        fase = {"run": "Pasir mengalir", "pause": "Menunggu...", "flip": "Membalik"}[self.state]
        lines = [f"FPS target: {target_fps}  (nyata: {real_fps:.0f})",
                 f"Fase: {fase}" + ("  [JEDA]" if paused else ""),
                 f"Dibalik: {self.flips}x"]
        for i, text in enumerate(lines):
            screen.blit(self.font.render(text, True, (255, 240, 210)), (28, 28 + i * 24))

        # dial timer: lingkaran Midpoint + jarum (rotasi + Bresenham)
        dx, dy, r = 725, 75, 40
        midpoint_circle(screen, dx, dy, r, DIAL_COLOR)
        midpoint_circle(screen, dx, dy, r - 1, DIAL_COLOR)
        hand = transform(mat_mul(translation(dx, dy), rotation(360 * p)), [(0, 0), (0, -(r - 6))])
        bresenham(screen, hand[0], hand[1], (255, 90, 80))
        bresenham(screen, (hand[0][0] + 1, hand[0][1]), (hand[1][0] + 1, hand[1][1]), (255, 90, 80))


# --------------------------------------------------------------------- MAIN
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Jam Pasir - Animasi 2D")
    clock = pygame.time.Clock()
    hg = Hourglass(load_assets())

    fps, paused, running = 60, False, True
    while running:
        dt = clock.tick(fps) / 1000.0            # (e) kontrol FPS
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    running = False
                elif e.key == pygame.K_SPACE:
                    paused = not paused
                elif e.key == pygame.K_r:
                    hg.reset()
                elif e.key == pygame.K_UP:
                    fps = min(120, fps + 10)
                elif e.key == pygame.K_DOWN:
                    fps = max(10, fps - 10)
        if not paused:
            hg.update(min(dt, 0.1))
        hg.draw(screen, fps, clock.get_fps(), paused)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()