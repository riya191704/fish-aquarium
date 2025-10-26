import pygame
import random
import math

# Initialize Pygame
pygame.init()

# Screen setup
WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(" Fish Aquarium ")

clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BUBBLE_COLOR = (170, 230, 255)
FOOD_COLOR = (255, 165, 0)
SAND_COLOR = (194, 178, 128)

FISH_COLORS = [
    (255, 100, 100), (255, 255, 100), (255, 170, 0),
    (255, 105, 180), (0, 200, 255), (180, 255, 180),
    (128, 0, 255), (0, 255, 128)
]

STONE_COLORS = [(120, 70, 40), (90, 60, 30), (150, 90, 50), (80, 50, 20)]
GRASS_COLORS = [(0, 180, 0), (0, 120, 0), (34, 139, 34), (0, 100, 0)]

# Global variables
fish_food = []  # List of tuples (x, y)

# Fish class
class Fish:
    def __init__(self, x, y, color, direction=1, size=1.0, pattern="straight", shape_type="ellipse"):
        self.x = x
        self.y = y
        self.color = color
        self.direction = direction
        self.size = size
        self.speed = random.uniform(1.0, 2.5)
        self.pattern = pattern
        self.phase = random.uniform(0,2*math.pi)
        self.shape_type = shape_type

    def move(self):
        if self.pattern == "zigzag":
            self.y += math.sin(pygame.time.get_ticks()*0.01 + self.phase)*1.5
        elif self.pattern == "wave":
            self.y += math.sin(self.x*0.05)*1.2

        # Move toward nearest food
        if fish_food:
            closest_food = min(fish_food, key=lambda f: math.hypot(f[0]-self.x, f[1]-self.y))
            fx, fy = closest_food
            distance = math.hypot(fx - self.x, fy - self.y)
            if distance < 200:
                self.x += (fx - self.x) * 0.02
                self.y += (fy - self.y) * 0.02
                self.direction = 1 if fx > self.x else -1
                if distance < 8:
                    fish_food.remove(closest_food)

        self.x += self.speed*self.direction
        if self.x > WIDTH+60 or self.x < -60:
            self.direction *= -1
            self.y = random.randint(100, HEIGHT-200)

    def draw(self):
        body_len = 60*self.size
        body_ht = 30*self.size
        tail_len = 20*self.size

        if self.shape_type == "ellipse":
            pygame.draw.ellipse(screen, self.color, (self.x, self.y, body_len, body_ht))
        else:
            points = [(self.x, self.y+body_ht//2),
                      (self.x+body_len, self.y),
                      (self.x+body_len, self.y+body_ht)]
            pygame.draw.polygon(screen, self.color, points)

        if self.direction == 1:
            tail_points = [(self.x, self.y + body_ht/2),
                           (self.x - tail_len, self.y),
                           (self.x - tail_len, self.y + body_ht)]
        else:
            tail_points = [(self.x + body_len, self.y + body_ht/2),
                           (self.x + body_len + tail_len, self.y),
                           (self.x + body_len + tail_len, self.y + body_ht)]
        pygame.draw.polygon(screen, self.color, tail_points)

        eye_x = self.x + (body_len*0.75 if self.direction==1 else body_len*0.25)
        eye_y = self.y + body_ht/3
        pygame.draw.circle(screen, WHITE, (int(eye_x), int(eye_y)), int(4*self.size))
        pygame.draw.circle(screen, BLACK, (int(eye_x), int(eye_y)), int(2*self.size))

# Bubble class
class Bubble:
    def __init__(self):
        self.x = random.randint(50, WIDTH-50)
        self.y = HEIGHT + random.randint(0,300)
        self.size = random.randint(3,8)
        self.speed = random.uniform(1,2)
        self.alpha = random.randint(50,150)

    def move(self):
        self.y -= self.speed
        if self.y < -10:
            self.y = HEIGHT + random.randint(0,300)
            self.x = random.randint(50, WIDTH-50)

    def draw(self):
        s = pygame.Surface((self.size*2, self.size*2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*BUBBLE_COLOR, self.alpha), (self.size,self.size), self.size, 1)
        screen.blit(s, (int(self.x-self.size), int(self.y-self.size)))

# Unique Plant class with multiple stems
class Plant:
    def __init__(self, x):
        self.x = x
        self.num_stems = random.randint(3, 7)
        self.stem_colors = random.choices(GRASS_COLORS, k=self.num_stems)
        self.stem_heights = [random.randint(50, 130) for _ in range(self.num_stems)]
        self.phase_offsets = [random.uniform(0, 2*math.pi) for _ in range(self.num_stems)]

    def draw(self, t):
        for i in range(self.num_stems):
            sway = math.sin(t*0.02 + self.phase_offsets[i]) * 5
            start_x = self.x + i*5
            start_y = HEIGHT
            end_x = start_x + sway
            end_y = HEIGHT - self.stem_heights[i]
            pygame.draw.line(screen, self.stem_colors[i], (start_x, start_y), (end_x, end_y), 4)

# Stone class with random shapes
class Stone:
    def __init__(self, x, y):
        self.x = x + random.randint(-10, 10)
        self.y = y + random.randint(-5, 5)
        self.width = random.randint(30, 70)
        self.height = random.randint(15, 30)
        self.color = random.choice(STONE_COLORS)

    def draw(self):
        pygame.draw.ellipse(screen, self.color, (self.x, self.y, self.width, self.height))

# Background with sand
def draw_background(t):
    for y in range(HEIGHT):
        ratio = y/HEIGHT
        r = int(0*(1-ratio)+0*ratio)
        g = int(180*(1-ratio)+50*ratio)
        b = int(220*(1-ratio)+80*ratio)
        pygame.draw.line(screen, (r,g,b), (0,y), (WIDTH,y))
    pygame.draw.rect(screen, SAND_COLOR, (0, HEIGHT-50, WIDTH, 50))

# Draw fish food
def draw_food():
    for fx, fy in fish_food:
        pygame.draw.circle(screen, FOOD_COLOR, (fx, fy), 6)

# Create objects
fishes = [Fish(random.randint(100,800), random.randint(100,400), random.choice(FISH_COLORS),
               random.choice([-1,1]), random.uniform(0.8,1.3), random.choice(["straight","zigzag","wave"]),
               random.choice(["ellipse","triangle"])) for _ in range(15)]
bubbles = [Bubble() for _ in range(60)]
plants = [Plant(x) for x in range(0, WIDTH, 30)]  # More dense grasses
stones = [Stone(x, HEIGHT-30) for x in range(0, WIDTH, 50)]  # More stones

# Main loop
running = True
time_tick = 0
while running:
    time_tick += 1
    draw_background(time_tick)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            fish_food.append(pygame.mouse.get_pos())

    # Draw stones
    for stone in stones:
        stone.draw()

    # Draw plants
    for plant in plants:
        plant.draw(time_tick)

    # Draw bubbles
    for bubble in bubbles:
        bubble.move()
        bubble.draw()

    # Draw fish
    for fish in fishes:
        fish.move()
        fish.draw()

    # Draw food
    draw_food()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
