# Procedurally generated map that fills in parcels when the screen approaches them so they're preloaded.
import pygame, math
import downtimer

screen = pygame.display.set_mode((1400, 1400))
screen.fill((0, 0, 0))
x0, y0 = 900, 900
scale = 0.003

viewrect = pygame.Rect(300, 300, 300, 300)

def rectdist(r1, r2):
    return max(r2.left - r1.right, r1.left - r2.right, r2.top - r1.bottom, r1.top - r2.bottom, 0)

class Parcel:
    def __init__(self, rect):
        self.name = rect
        self.rect = pygame.Rect(rect)
        self.surf = None
        self.active = False
    def activate(self, active):
        if self.active == active: return
        if active:
            downtimer.add(self.task(), self.name)
        else:
            self.surf = None
            downtimer.remove(self.name)
        self.active = active
    def getcolor(self, x, y):
        c = ((x - x0) * scale + 1j * (y - y0) * scale) * (0.8 - 0.6j)
        z = 0
        k = 60
        while k < 200 and abs(z) < 2:
            z = z ** 2 + c
            k += 2
        return k, k, k
    def task(self):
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

clock = pygame.time.Clock()
playing = True
while playing:
    dt = clock.tick(60) * 0.001
    for event in pygame.event.get():
        if event.type == pygame.QUIT: playing = False
    keys = pygame.key.get_pressed()
    if keys[pygame.K_ESCAPE]: playing = False
    viewrect.x += 300 * dt * (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT])
    viewrect.y += 300 * dt * (keys[pygame.K_DOWN] - keys[pygame.K_UP])
    for pname, parcel in parcels.items():
        parcel.activate(parcel.distanceoffscreen() < 200)
    downtimer.sort(key = lambda name: parcels[name].distanceoffscreen())
    mustkey = lambda name: parcels[name].distanceoffscreen() == 0
    downtimer.run(0.005, mustkey = mustkey)
    for pname, parcel in parcels.items():
        parcel.draw()
    pygame.draw.rect(screen, (255, 255, 0), viewrect,  width = 1)
    pygame.display.flip()

