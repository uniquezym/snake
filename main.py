import pygame
import sys
import random
import math
import os

pygame.init()
pygame.mixer.init()

WIDTH = 800
HEIGHT = 600
CELL_SIZE = 20
INFO_HEIGHT = 50

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
DARK_GREEN = (0, 155, 0)
LIGHT_GREEN = (50, 255, 50)
YELLOW = (255, 255, 0)
GRAY = (100, 100, 100)
ORANGE = (255, 165, 0)
PINK = (255, 192, 203)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
BLUE = (0, 100, 255)
GOLD = (255, 215, 0)
DIAMOND = (185, 242, 255)
BROWN = (139, 69, 19)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('贪吃蛇游戏')
clock = pygame.time.Clock()

HIGH_SCORE_FILE = 'high_score.txt'

def get_font(size):
    try:
        return pygame.font.SysFont('Microsoft YaHei', size)
    except:
        try:
            return pygame.font.SysFont('SimHei', size)
        except:
            return pygame.font.Font(None, size)

title_font = get_font(40)
big_font = get_font(28)
font = get_font(22)
small_font = get_font(18)


class SoundManager:
    def __init__(self):
        self.enabled = False
        self.sounds = {}
        self.init_sounds()

    def init_sounds(self):
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=1024)
            self.create_sounds()
            self.enabled = True
        except Exception as e:
            print("Sound system disabled")
            self.enabled = False

    def create_sounds(self):
        try:
            self.sounds['eat'] = self.make_beep(800, 0.2, 0.4)
            self.sounds['eat_gold'] = self.make_beep(1000, 0.25, 0.45)
            self.sounds['eat_diamond'] = self.make_beep(1200, 0.3, 0.5)
            self.sounds['eat_apple'] = self.make_beep(900, 0.22, 0.42)
            self.sounds['death'] = self.make_noise(0.5)
            self.sounds['levelup'] = self.make_melody([523, 659, 784, 1047], 0.15)
            self.sounds['powerup'] = self.make_melody([400, 600, 800, 1000], 0.1)
        except Exception as e:
            print(f"Create sounds error: {e}")
            self.enabled = False

    def make_beep(self, freq, duration, volume):
        try:
            samples = int(22050 * duration)
            arr = bytearray()
            for i in range(samples):
                t = i / 22050.0
                envelope = 1.0 - (i / samples) * 0.5
                value = int(32767 * volume * envelope * math.sin(2 * math.pi * freq * t))
                arr.extend([value & 0xFF, (value >> 8) & 0xFF])
            return pygame.mixer.Sound(buffer=bytes(arr))
        except:
            return None

    def make_noise(self, duration):
        try:
            samples = int(22050 * duration)
            arr = bytearray()
            for i in range(samples):
                envelope = math.exp(-i / (samples * 0.2))
                value = int(200 * envelope * (random.random() * 2 - 1))
                arr.extend([(value + 128) & 0xFF, (value + 128) & 0xFF])
            return pygame.mixer.Sound(buffer=bytes(arr))
        except:
            return None

    def make_melody(self, freqs, note_duration):
        try:
            arr = bytearray()
            for freq in freqs:
                samples = int(22050 * note_duration)
                for i in range(samples):
                    t = i / 22050.0
                    envelope = 1.0 if i < samples * 0.8 else 1.0 - (i - samples * 0.8) / (samples * 0.2)
                    value = int(25000 * envelope * math.sin(2 * math.pi * freq * t))
                    arr.extend([value & 0xFF, (value >> 8) & 0xFF])
            return pygame.mixer.Sound(buffer=bytes(arr))
        except:
            return None

    def play_eat(self, food_type):
        if not self.enabled:
            return
        key = f'eat_{food_type}'
        if key not in self.sounds or self.sounds[key] is None:
            key = 'eat'
        try:
            if self.sounds.get(key):
                self.sounds[key].play()
        except Exception as e:
            pass

    def play(self, name):
        if not self.enabled:
            return
        try:
            if name in self.sounds and self.sounds[name]:
                self.sounds[name].play()
        except:
            pass


sound_manager = SoundManager()


def load_high_score():
    try:
        if os.path.exists(HIGH_SCORE_FILE):
            with open(HIGH_SCORE_FILE, 'r') as f:
                return int(f.read().strip())
    except:
        pass
    return 0


def save_high_score(score):
    try:
        with open(HIGH_SCORE_FILE, 'w') as f:
            f.write(str(score))
    except:
        pass


class Particle:
    def __init__(self, x, y, color, size=None, vel=None):
        self.x = x
        self.y = y
        self.color = color
        self.size = size if size else random.randint(2, 5)
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(1, 4) if not vel else vel
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = 1.0
        self.decay = random.uniform(0.02, 0.05)
        self.gravity = 0.05

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.life -= self.decay
        self.size = max(0, int(self.size * self.life))

    def draw(self):
        if self.size > 0:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)


class TrailEffect:
    def __init__(self):
        self.trail = []

    def add_segment(self, pos):
        self.trail.append({'pos': pos, 'alpha': 0.3})
        if len(self.trail) > 3:
            self.trail.pop(0)

    def update(self):
        for t in self.trail:
            t['alpha'] -= 0.03
        self.trail = [t for t in self.trail if t['alpha'] > 0]

    def draw(self):
        for t in self.trail:
            alpha = int(t['alpha'] * 255)
            color = (LIGHT_GREEN[0], LIGHT_GREEN[1], LIGHT_GREEN[2])
            rect = pygame.Rect(t['pos'][0], t['pos'][1], CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, WHITE, rect, 1)


class PowerUp:
    TYPES = {
        'slow': {'color': BLUE, 'duration': 5000, 'prob': 0.15, 'name': 'SLOW'},
        'fast': {'color': ORANGE, 'duration': 3000, 'prob': 0.10, 'name': 'FAST'},
        'shield': {'color': GOLD, 'duration': 3000, 'prob': 0.05, 'name': 'SHIELD'},
        'warp': {'color': PURPLE, 'duration': 5000, 'prob': 0.10, 'name': 'WARP'}
    }

    def __init__(self):
        self.active = False
        self.type = None
        self.start_time = 0
        self.duration = 0

    def activate(self, power_type):
        self.type = power_type
        self.active = True
        self.start_time = pygame.time.get_ticks()
        self.duration = self.TYPES[power_type]['duration']

    def update(self):
        if self.active:
            elapsed = pygame.time.get_ticks() - self.start_time
            if elapsed >= self.duration:
                self.active = False
                self.type = None

    def is_active(self, power_type=None):
        if power_type:
            return self.active and self.type == power_type
        return self.active

    def get_remaining_time(self):
        if self.active:
            elapsed = pygame.time.get_ticks() - self.start_time
            return max(0, self.duration - elapsed)
        return 0

    def draw(self, surface=None):
        if self.active and self.type:
            color = self.TYPES[self.type]['color']
            pulse = abs(math.sin(pygame.time.get_ticks() * 0.01)) * 0.3 + 0.7
            glow_color = (min(255, int(color[0] * pulse)),
                         min(255, int(color[1] * pulse)),
                         min(255, int(color[2] * pulse)))
            return glow_color
        return None


class Obstacle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = CELL_SIZE

    def draw(self):
        rect = pygame.Rect(self.x, self.y, self.size, self.size)
        pygame.draw.rect(screen, BROWN, rect)
        pygame.draw.rect(screen, (100, 50, 20), rect, 2)
        pygame.draw.line(screen, (80, 40, 15), (self.x + 3, self.y + 3), (self.x + self.size - 3, self.y + self.size - 3), 2)


class Food:
    TYPES = {
        'normal': {'color': RED, 'score_mult': 1, 'grow': False, 'prob': 0.50},
        'gold': {'color': GOLD, 'score_mult': 2, 'grow': False, 'prob': 0.20},
        'diamond': {'color': DIAMOND, 'score_mult': 3, 'grow': True, 'prob': 0.15},
        'apple': {'color': (200, 50, 50), 'score_mult': 1, 'grow': True, 'prob': 0.15}
    }

    def __init__(self):
        self.position = (0, 0)
        self.type = 'normal'
        self.pulse_time = 0

    def spawn(self, snake_positions=None, obstacles=None, powerup_active=False):
        if powerup_active and random.random() < 0.3:
            power_types = list(PowerUp.TYPES.keys())
            weights = [PowerUp.TYPES[t]['prob'] for t in power_types]
            self.type = random.choices(power_types, weights=weights)[0]
        else:
            food_types = list(Food.TYPES.keys())
            weights = [Food.TYPES[t]['prob'] for t in food_types]
            self.type = random.choices(food_types, weights=weights)[0]

        max_attempts = 100
        for _ in range(max_attempts):
            x = random.randint(0, (WIDTH - CELL_SIZE) // CELL_SIZE) * CELL_SIZE
            min_y = (INFO_HEIGHT + CELL_SIZE - 1) // CELL_SIZE * CELL_SIZE
            y = random.randint(min_y // CELL_SIZE, (HEIGHT - CELL_SIZE) // CELL_SIZE) * CELL_SIZE
            self.position = (x, y)

            valid = True
            if snake_positions and self.position in snake_positions:
                valid = False
            if obstacles and any(o.x == x and o.y == y for o in obstacles):
                valid = False

            if valid:
                break

        self.pulse_time = 0

    def draw(self):
        x, y = self.position
        cx, cy = x + CELL_SIZE // 2, y + CELL_SIZE // 2
        base_color = Food.TYPES[self.type]['color']

        self.pulse_time += 0.1
        pulse = abs(math.sin(self.pulse_time)) * 0.3 + 0.7

        if self.type == 'diamond':
            points = [
                (cx, cy - 8),
                (cx + 6, cy),
                (cx, cy + 8),
                (cx - 6, cy)
            ]
            glow_color = tuple(min(255, int(c * pulse)) for c in base_color)
            pygame.draw.polygon(screen, glow_color, points)
            pygame.draw.polygon(screen, WHITE, points, 2)
        elif self.type == 'apple':
            glow_color = tuple(min(255, int(c * pulse)) for c in base_color)
            pygame.draw.circle(screen, glow_color, (cx, cy + 1), 7)
            pygame.draw.circle(screen, glow_color, (cx, cy + 1), 7, 2)
            leaf_rect = pygame.Rect(cx - 1, cy - 8, 3, 4)
            pygame.draw.rect(screen, GREEN, leaf_rect)
        elif self.type == 'gold':
            glow_color = tuple(min(255, int(c * pulse)) for c in base_color)
            pygame.draw.circle(screen, glow_color, (cx, cy), 8)
            pygame.draw.circle(screen, WHITE, (cx, cy), 8, 2)
            star_points = [(cx + dx, cy + dy) for dx, dy in [(-3, -3), (0, -5), (3, -3), (5, 0), (3, 3), (0, 5), (-3, 3), (-5, 0)]]
            pygame.draw.polygon(screen, YELLOW, star_points)
        else:
            glow_color = tuple(min(255, int(c * pulse)) for c in base_color)
            pygame.draw.circle(screen, glow_color, (cx, cy), 7)
            pygame.draw.circle(screen, WHITE, (cx, cy), 7, 2)


class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        self.length = 3
        center_y = ((HEIGHT + INFO_HEIGHT) // 2 // CELL_SIZE) * CELL_SIZE
        self.positions = [(WIDTH // 2, center_y)]
        self.direction = random.choice([pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT])
        self.grow = False
        self.trail = TrailEffect()

    def get_head(self):
        return self.positions[0]

    def get_new_head_position(self, direction):
        head_x, head_y = self.get_head()
        if direction == pygame.K_UP:
            return (head_x, head_y - CELL_SIZE)
        elif direction == pygame.K_DOWN:
            return (head_x, head_y + CELL_SIZE)
        elif direction == pygame.K_LEFT:
            return (head_x - CELL_SIZE, head_y)
        else:
            return (head_x + CELL_SIZE, head_y)

    def move(self, direction, warp_active=False):
        new_head = self.get_new_head_position(direction)

        if warp_active:
            head_x, head_y = new_head
            if head_x < 0:
                new_head = (WIDTH - CELL_SIZE, head_y)
            elif head_x >= WIDTH:
                new_head = (0, head_y)
            elif head_y < INFO_HEIGHT:
                new_head = (head_x, HEIGHT - CELL_SIZE)
            elif head_y >= HEIGHT:
                new_head = (head_x, INFO_HEIGHT)

        if self.grow:
            self.positions = [new_head] + self.positions
            self.grow = False
        else:
            self.trail.add_segment(self.positions[-1])
            self.positions = [new_head] + self.positions[:-1]

        self.direction = direction

    def queue_direction(self, key):
        pass

    def check_collision_with_new_head(self, new_head, obstacles=None, warp_active=False):
        head_x, head_y = new_head

        if warp_active:
            return False

        if head_x < 0 or head_x >= WIDTH or head_y < INFO_HEIGHT or head_y >= HEIGHT:
            return True

        if new_head in self.positions[:-1]:
            return True

        if obstacles:
            for obs in obstacles:
                if new_head == (obs.x, obs.y):
                    return True

        return False

    def draw(self, is_game_over=False):
        positions_count = len(self.positions)

        self.trail.update()
        self.trail.draw()

        for i, pos in enumerate(self.positions):
            if i == 0:
                color = LIGHT_GREEN
            elif i == positions_count - 1:
                color = DARK_GREEN
            else:
                color = GREEN

            rect = pygame.Rect(pos[0], pos[1], CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, WHITE, rect, 1)

            if i == 0 and not is_game_over:
                self.draw_face(pos, self.direction)

    def draw_face(self, pos, direction):
        x, y = pos
        cx, cy = x + CELL_SIZE // 2, y + CELL_SIZE // 2

        eye_size = 4

        if direction == pygame.K_UP:
            left_eye = (cx - 5, cy - 4)
            right_eye = (cx + 1, cy - 4)
        elif direction == pygame.K_DOWN:
            left_eye = (cx - 5, cy + 2)
            right_eye = (cx + 1, cy + 2)
        elif direction == pygame.K_LEFT:
            left_eye = (cx - 4, cy - 5)
            right_eye = (cx - 4, cy + 1)
        else:
            left_eye = (cx + 2, cy - 5)
            right_eye = (cx + 2, cy + 1)

        pygame.draw.rect(screen, WHITE, (*left_eye, eye_size, eye_size))
        pygame.draw.rect(screen, WHITE, (*right_eye, eye_size, eye_size))


class Explosion:
    def __init__(self, positions, colors):
        self.particles = []

        for pos in positions:
            for _ in range(10):
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(2, 6)
                size = random.randint(3, 8)
                color = random.choice(colors)
                self.particles.append({
                    'pos': [pos[0] + CELL_SIZE // 2, pos[1] + CELL_SIZE // 2],
                    'vel': [math.cos(angle) * speed, math.sin(angle) * speed],
                    'size': size,
                    'color': color,
                    'life': 1.0
                })

        self.fade_speed = 0.025
        self.gravity = 0.1

    def update(self):
        for p in self.particles:
            p['pos'][0] += p['vel'][0]
            p['pos'][1] += p['vel'][1]
            p['vel'][1] += self.gravity
            p['life'] -= self.fade_speed
            p['size'] = max(0, int(p['size'] * p['life']))

        self.particles = [p for p in self.particles if p['life'] > 0]

    def draw(self):
        for p in self.particles:
            if p['size'] > 0:
                pygame.draw.circle(screen, p['color'], (int(p['pos'][0]), int(p['pos'][1])), p['size'])

    def is_finished(self):
        return len(self.particles) == 0


class Game:
    def __init__(self):
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.level = 1
        self.foods_eaten_in_level = 0
        self.game_over = False
        self.paused = False
        self.explosion = None
        self.particles = []
        self.powerup = PowerUp()
        self.obstacles = []
        self.high_score = load_high_score()
        self.new_high_score = False
        self.level_up_effect = False
        self.level_up_effect_time = 0
        self.show_start_screen()

    def get_fps_for_level(self, level):
        base_fps = 5
        return base_fps + (level - 1) * 2

    def get_effective_fps(self):
        fps = self.get_fps_for_level(self.level)
        if self.powerup.is_active('slow'):
            fps = max(3, fps // 2)
        elif self.powerup.is_active('fast'):
            fps = min(30, fps * 2)
        return fps

    def get_food_needed_for_level(self, level):
        return level * 5

    def spawn_obstacles(self):
        self.obstacles = []
        num_obstacles = self.level * 2
        for _ in range(num_obstacles):
            while True:
                x = random.randint(0, (WIDTH - CELL_SIZE) // CELL_SIZE) * CELL_SIZE
                y = random.randint((INFO_HEIGHT + CELL_SIZE) // CELL_SIZE, (HEIGHT - CELL_SIZE) // CELL_SIZE) * CELL_SIZE
                pos = (x, y)
                if pos not in self.snake.positions and pos != self.food.position:
                    if not any(o.x == x and o.y == y for o in self.obstacles):
                        self.obstacles.append(Obstacle(x, y))
                        break

    def draw_info_bar(self):
        pygame.draw.rect(screen, (20, 20, 20), (0, 0, WIDTH, INFO_HEIGHT))
        pygame.draw.line(screen, GRAY, (0, INFO_HEIGHT - 1), (WIDTH, INFO_HEIGHT - 1), 2)

        score_text = font.render(f'得分: {self.score}', True, WHITE)
        screen.blit(score_text, (20, 15))

        level_text = font.render(f'级别: LV{self.level}', True, YELLOW)
        screen.blit(level_text, (150, 15))

        speed_text = small_font.render(f'速度: {self.get_effective_fps()}', True, GRAY)
        screen.blit(speed_text, (250, 18))

        food_needed = self.get_food_needed_for_level(self.level)
        if self.level < 10:
            progress_text = small_font.render(f'下级进度: {self.foods_eaten_in_level}/{food_needed}', True, WHITE)
        else:
            progress_text = small_font.render('已满级!', True, YELLOW)
        screen.blit(progress_text, (WIDTH - 180, 18))

        if self.powerup.active:
            glow_color = self.powerup.draw()
            power_text = small_font.render(f'道具: {PowerUp.TYPES[self.powerup.type]["name"]}', True, glow_color)
            screen.blit(power_text, (350, 18))
            remaining = self.powerup.get_remaining_time() // 1000
            time_text = small_font.render(f'{remaining}s', True, glow_color)
            screen.blit(time_text, (450, 18))

    def show_start_screen(self):
        screen.fill(BLACK)
        pygame.draw.rect(screen, (20, 20, 20), (0, 0, WIDTH, INFO_HEIGHT))
        pygame.draw.line(screen, GRAY, (0, INFO_HEIGHT - 1), (WIDTH, INFO_HEIGHT - 1), 2)

        title_text = title_font.render('贪 吃 蛇 游 戏', True, GREEN)
        title_rect = title_text.get_rect(center=(WIDTH // 2, HEIGHT // 3 - 30))
        screen.blit(title_text, title_rect)

        line_surface = pygame.Surface((200, 2))
        line_surface.fill(GREEN)
        line_rect = line_surface.get_rect(center=(WIDTH // 2, HEIGHT // 3 + 10))
        screen.blit(line_surface, line_rect)

        start_text = big_font.render('按 SPACE 开始游戏', True, WHITE)
        start_rect = start_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40))
        screen.blit(start_text, start_rect)

        instructions = [
            '方向键 ← ↑ ↓ → 控制蛇的移动',
            '吃食物获得分数，每5个升级',
            '收集道具获得特殊能力',
            '避开障碍物和自己的身体'
        ]

        for i, text in enumerate(instructions):
            text_surface = small_font.render(text, True, GRAY)
            text_rect = text_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 20 + i * 30))
            screen.blit(text_surface, text_rect)

        hint_text = small_font.render('P - 暂停  |  ESC - 退出', True, (80, 80, 80))
        hint_rect = hint_text.get_rect(center=(WIDTH // 2, HEIGHT - 50))
        screen.blit(hint_text, hint_rect)

        high_score_text = font.render(f'最高分: {self.high_score}', True, GOLD)
        high_score_rect = high_score_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 160))
        screen.blit(high_score_text, high_score_rect)

        pygame.display.flip()

        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        waiting = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if not self.game_over and not self.paused:
                    if event.key in [pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT]:
                        opposite_directions = {
                            pygame.K_UP: pygame.K_DOWN,
                            pygame.K_DOWN: pygame.K_UP,
                            pygame.K_LEFT: pygame.K_RIGHT,
                            pygame.K_RIGHT: pygame.K_LEFT
                        }
                        if event.key != opposite_directions.get(self.snake.direction):
                            self.snake.direction = event.key
                    elif event.key == pygame.K_p:
                        self.paused = True
                elif self.paused:
                    if event.key == pygame.K_p:
                        self.paused = False
                elif self.game_over:
                    if event.key == pygame.K_SPACE:
                        self.restart()

    def update(self):
        if self.explosion:
            self.explosion.update()
            return

        if self.level_up_effect:
            elapsed = pygame.time.get_ticks() - self.level_up_effect_time
            if elapsed > 500:
                self.level_up_effect = False

        if not self.game_over and not self.paused:
            self.powerup.update()

            new_head = self.snake.get_new_head_position(self.snake.direction)

            warp_active = self.powerup.is_active('warp')
            shield_active = self.powerup.is_active('shield')

            if self.snake.check_collision_with_new_head(new_head, self.obstacles if self.level >= 3 else None, warp_active):
                if not shield_active:
                    self.game_over = True
                    self.explosion = Explosion(self.snake.positions, [GREEN, LIGHT_GREEN, DARK_GREEN, YELLOW, ORANGE, WHITE])
                    sound_manager.play('death')
                    if self.score > self.high_score:
                        self.high_score = self.score
                        self.new_high_score = True
                        save_high_score(self.high_score)
                    return

            self.snake.move(self.snake.direction, warp_active)

            if new_head == self.food.position:
                food_type = self.food.type
                score_mult = Food.TYPES[food_type]['score_mult']
                grow = Food.TYPES[food_type]['grow']

                if grow:
                    self.snake.grow = True
                    self.snake.length += 1

                self.score += self.level * 10 * score_mult
                self.foods_eaten_in_level += 1

                for _ in range(8):
                    color = Food.TYPES[food_type]['color']
                    self.particles.append(Particle(
                        new_head[0] + CELL_SIZE // 2,
                        new_head[1] + CELL_SIZE // 2,
                        color
                    ))

                if food_type in PowerUp.TYPES:
                    self.powerup.activate(food_type)
                    sound_manager.play('powerup')
                else:
                    sound_manager.play_eat(food_type)

                self.food.spawn(self.snake.positions, self.obstacles, self.powerup.active)

                food_needed = self.get_food_needed_for_level(self.level)
                if self.foods_eaten_in_level >= food_needed and self.level < 10:
                    self.level += 1
                    self.foods_eaten_in_level = 0
                    self.level_up_effect = True
                    self.level_up_effect_time = pygame.time.get_ticks()
                    sound_manager.play('levelup')
                    if self.level >= 3:
                        self.spawn_obstacles()

        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]

    def draw(self):
        screen.fill(BLACK)

        for x in range(0, WIDTH, CELL_SIZE):
            pygame.draw.line(screen, (30, 30, 30), (x, INFO_HEIGHT), (x, HEIGHT))
        for y in range(INFO_HEIGHT, HEIGHT, CELL_SIZE):
            pygame.draw.line(screen, (30, 30, 30), (0, y), (WIDTH, y))

        for obs in self.obstacles:
            obs.draw()

        if not self.game_over:
            self.snake.draw(is_game_over=False)

        if hasattr(self.food, 'position'):
            self.food.draw()

        for p in self.particles:
            p.draw()

        self.draw_info_bar()

        if self.level_up_effect:
            flash_alpha = abs(math.sin(pygame.time.get_ticks() * 0.02)) * 100
            flash_surface = pygame.Surface((WIDTH, HEIGHT))
            flash_surface.fill((0, 255, 0))
            flash_surface.set_alpha(int(flash_alpha))
            screen.blit(flash_surface, (0, 0))

        if self.explosion:
            self.snake.draw(is_game_over=True)
            self.explosion.draw()

        if self.powerup.active and not self.game_over:
            glow_color = self.powerup.draw()
            head = self.snake.get_head()
            head_cx, head_cy = head[0] + CELL_SIZE // 2, head[1] + CELL_SIZE // 2
            pulse_size = int(abs(math.sin(pygame.time.get_ticks() * 0.01)) * 5 + 10)
            pygame.draw.circle(screen, glow_color, (head_cx, head_cy), pulse_size, 2)

        if self.paused:
            pause_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pause_overlay.fill((0, 0, 0, 180))
            screen.blit(pause_overlay, (0, 0))

            pause_text = title_font.render('暂 停', True, WHITE)
            pause_rect = pause_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40))
            screen.blit(pause_text, pause_rect)

            hint_text = font.render('按 P 继续游戏', True, GRAY)
            hint_rect = hint_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 20))
            screen.blit(hint_text, hint_rect)

        if self.game_over and (self.explosion is None or self.explosion.is_finished()):
            game_over_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            game_over_overlay.fill((0, 0, 0, 200))
            screen.blit(game_over_overlay, (0, 0))

            if self.new_high_score:
                new_record_text = title_font.render('新 纪 录!', True, GOLD)
                new_record_rect = new_record_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 130))
                screen.blit(new_record_text, new_record_rect)

            game_over_text = title_font.render('游 戏 结 束', True, RED)
            game_over_rect = game_over_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 80))
            screen.blit(game_over_text, game_over_rect)

            line_surface = pygame.Surface((150, 2))
            line_surface.fill(RED)
            line_rect = line_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40))
            screen.blit(line_surface, line_rect)

            final_score_text = big_font.render(f'最终得分: {self.score}', True, WHITE)
            final_score_rect = final_score_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 10))
            screen.blit(final_score_text, final_score_rect)

            final_level_text = font.render(f'达到级别: LV{self.level}', True, YELLOW)
            final_level_rect = final_level_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))
            screen.blit(final_level_text, final_level_rect)

            restart_text = font.render('按 SPACE 重新开始', True, GRAY)
            restart_rect = restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 100))
            screen.blit(restart_text, restart_rect)

        pygame.display.flip()

    def restart(self):
        self.snake.reset()
        self.food.spawn()
        self.score = 0
        self.level = 1
        self.foods_eaten_in_level = 0
        self.game_over = False
        self.paused = False
        self.explosion = None
        self.particles = []
        self.powerup = PowerUp()
        self.obstacles = []
        self.new_high_score = False
        self.level_up_effect = False

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            if self.explosion:
                clock.tick(30)
            else:
                clock.tick(self.get_effective_fps())


if __name__ == '__main__':
    game = Game()
    game.run()
