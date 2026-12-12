# Procedurally generated map that fills in parcels when the viewport approaches them so they're preloaded.
import pygame, math
import downtimer

screen = pygame.display.set_mode((1400, 1400))
pygame.display.set_caption("downtimer.py viewport demo")
pygame.font.init()
font = pygame.font.Font(None, 22)

screen.fill((0, 0, 0))
x0, y0 = 900, 900
scale = 0.003

viewrect = pygame.Rect(300, 300, 300, 300)

def rectdist(r1, r2):
    return max(r2.left - r1.right, r1.left - r2.right, r2.top - r1.bottom, r1.top - r2.bottom, 0)

class Parcel:
    def __init__(self, rect):
        self.name = tuple(rect)
        self.rect = pygame.Rect(rect)
        self.surf = None
        self.active = False
    def activate(self, active):
        if self.active == active: return
        if active:
            self.task = downtimer.Task(self.name, self.run)
        else:
            self.surf = None
            self.task.remove()
            self.task = None
        self.active = active
    def getcolor(self, x, y):
        c = ((x - x0) * scale + 1j * (y - y0) * scale) * (0.8 - 0.6j)
        z = 0
        k = 60
        while k < 200 and abs(z) < 2:
            z = z ** 2 + c
            k += 2
        return k, k, k
    def run(self):
        self.surf = pygame.Surface(self.rect.size).convert_alpha()
        yield
        self.surf.fill((0, 0, 0))
        yield
        for y in range(self.rect.h):
            for x in range(self.rect.w):
                color = self.getcolor(self.rect.x + x, self.rect.y + y)
                self.surf.set_at((x, y), color)
            yield
    def draw(self):
        if self.surf is not None:
            screen.blit(self.surf, self.rect)
        else:
            screen.fill((0, 0, 0), self.rect)
    def distanceoffscreen(self):
        return rectdist(self.rect, viewrect)

parcels = {}

for x in range(0, 1400, 100):
    for y in range(0, 1400, 100):
        rect = x, y, 100, 100
        parcels[rect] = Parcel(rect)

def cycle_value(value, values):
    return min([v for v in values if v > value] or values)

clock = pygame.time.Clock()
playing = True
dt = 0.003
mustcover = False
while playing:
    dtick = clock.tick(60) * 0.001
    for event in pygame.event.get():
        if event.type == pygame.QUIT: playing = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: playing = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_1: dt = cycle_value(dt, [0.001, 0.003, 0.01, 0.03, 0.1])
        if event.type == pygame.KEYDOWN and event.key == pygame.K_2: mustcover = not mustcover
    keys = pygame.key.get_pressed()
    viewrect.x += 300 * dtick * (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT])
    viewrect.y += 300 * dtick * (keys[pygame.K_DOWN] - keys[pygame.K_UP])
    for pname, parcel in parcels.items():
        parcel.activate(parcel.distanceoffscreen() < 200)
    downtimer.sort(key = lambda name: parcels[name].distanceoffscreen())
    mustkey = (lambda name: parcels[name].distanceoffscreen() == 0) if mustcover else None
    downtimer.run(dt, mustkey = mustkey)
    for pname, parcel in parcels.items():
        parcel.draw()
    pygame.draw.rect(screen, (255, 255, 0), viewrect,  width = 1)
    text = [
        f"Parcel tasks are prioritized by distance from viewport.",
        f"Arrows: move viewport.",
        f"dt: {dt}sec. Press 1 to cycle.",
        f"Require coverage: {mustcover}. Press 2 to toggle.",
    ]
    for j, line in enumerate(text):
        screen.blit(font.render(line, True, (255, 255, 255)), [4, 4 + 24 * j])
    pygame.display.flip()

