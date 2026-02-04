import arcade
import random
import math

SCREEN_TITLE = "Cyber Clicker: Neon Pulse"
INITIAL_SPAWN_RATE = 1.0
MIN_SPAWN_RATE = 0.25
LIFETIME = 2.0

# Цветовая палитра
COLORS = {
    'bg': (15, 15, 25),
    'cyan': (0, 255, 255),
    'pink': (255, 50, 200),
    'gold': (255, 215, 0),
    'text': (255, 255, 255),
    'text_glow': (100, 200, 255)
}

class Particle(arcade.SpriteCircle):
    def __init__(self, x, y, color):
        super().__init__(random.randint(3, 8), color)
        self.center_x, self.center_y = x, y
        speed = random.uniform(3, 8)
        angle = random.uniform(0, 360)
        self.change_x = speed * math.cos(math.radians(angle))
        self.change_y = speed * math.sin(math.radians(angle))
        self.alpha = 255
        self.decay = random.uniform(5, 10)

    def update_logic(self):
        self.center_x += self.change_x
        self.center_y += self.change_y
        self.alpha -= self.decay
        if self.alpha <= 0:
            self.remove_from_sprite_lists()

class Target(arcade.SpriteCircle):
    def __init__(self, sprite_type, x, y):
        color = COLORS['cyan'] if sprite_type == 0 else COLORS['pink']
        super().__init__(50, color)
        self.sprite_type = sprite_type
        self.center_x, self.center_y = x, y
        self.lifetime = LIFETIME
        self.max_lifetime = LIFETIME
        self.pulse_phase = random.uniform(0, 6.28)

    def update_logic(self, dt):
        self.lifetime -= dt
        perc = self.lifetime / self.max_lifetime
        
        # Плавная пульсация
        pulse = 1.0 + 0.1 * math.sin(10 * (1 - perc) + self.pulse_phase)
        self.scale = arcade.math.lerp(0.3, 1.0, perc) * pulse
        self.alpha = int(arcade.math.lerp(180, 255, perc))
        
        if self.lifetime <= 0:
            self.remove_from_sprite_lists()

class GameView(arcade.View):
    def __init__(self):
        super().__init__()
        self.targets = arcade.SpriteList()
        self.particles = arcade.SpriteList()
        self.score = 0
        self.combo = 0
        self.spawn_timer = 0
        self.spawn_rate = INITIAL_SPAWN_RATE
        self.hit_effects = []
        
        # Анимация счета
        self.score_display = 0
        self.score_target = 0

    def on_show_view(self):
        arcade.set_background_color(COLORS['bg'])

    def on_mouse_press(self, x, y, button, modifiers):
        hit_list = arcade.get_sprites_at_point((x, y), self.targets)

        if hit_list:
            target = hit_list[0]
            is_left = button == arcade.MOUSE_BUTTON_LEFT and target.sprite_type == 0
            is_right = button == arcade.MOUSE_BUTTON_RIGHT and target.sprite_type == 1
            
            if is_left or is_right:
                self.on_hit(target)
            else:
                self.on_fail()
        else:
            self.on_fail()

    def on_hit(self, target):
        self.combo += 1
        self.score_target += 10 * self.combo
        self.spawn_rate = max(MIN_SPAWN_RATE, self.spawn_rate * 0.95)
        
        # Создаём частицы с эффектом взрыва
        for _ in range(25):
            color = COLORS['cyan'] if target.sprite_type == 0 else COLORS['pink']
            self.particles.append(Particle(target.center_x, target.center_y, color))
        
        target.remove_from_sprite_lists()

    def on_fail(self):
        self.combo = 0
        self.spawn_rate = INITIAL_SPAWN_RATE
        # Создаём серые частицы при промахе
        for _ in range(10):
            x = random.randint(100, self.window.width - 100)
            y = random.randint(100, self.window.height - 100)
            self.particles.append(Particle(x, y, (100, 100, 100)))

    def on_update(self, delta_time):
        for t in self.targets: t.update_logic(delta_time)
        for p in self.particles: p.update_logic()
        
        # Плавная анимация счёта
        if self.score_display < self.score_target:
            self.score_display = min(self.score_target, self.score_display + int(50 * delta_time))
        elif self.score_display > self.score_target:
            self.score_display = max(self.score_target, self.score_display - int(50 * delta_time))

        self.spawn_timer += delta_time
        if self.spawn_timer >= self.spawn_rate:
            w, h = self.window.width, self.window.height
            self.targets.append(Target(random.randint(0, 1), 
                                       random.randint(120, w-120), 
                                       random.randint(120, h-120)))
            self.spawn_timer = 0

    def on_draw(self):
        self.clear()
        
        # Рисуем свечение под целями
        for t in self.targets:
            color_list = list(t.color[:3]) + [40]
            arcade.draw_circle_filled(t.center_x, t.center_y, t.width * 1.2, color_list)
            
        self.particles.draw()
        self.targets.draw()
        self.draw_ui()

    def draw_ui(self):
        w, h = self.window.width, self.window.height
        
        # Красивый счёт с тенью и контуром
        score_str = f"{self.score_display:,}"
        
        # Тень текста
        arcade.draw_text(score_str, w/2 + 3, h - 58, (0, 0, 0), 72, 
                         align="center", anchor_x="center", bold=True)
        
        # Основной текст с градиентным эффектом
        arcade.draw_text(score_str, w/2, h - 60, COLORS['text'], 70, 
                         align="center", anchor_x="center", bold=True)
        
        # Комбо эффект
        if self.combo > 1:
            combo_color = COLORS['gold'] if self.combo >= 5 else (0, 255, 150)
            combo_text = f"COMBO x{self.combo}"
            
            # Тень комбо
            arcade.draw_text(combo_text, w/2 + 2, h - 125, (0, 0, 0), 28, 
                             align="center", anchor_x="center")
            # Комбо текст
            arcade.draw_text(combo_text, w/2, h - 125, combo_color, 26, 
                             align="center", anchor_x="center", bold=True)
            
            # Бонус очков за комбо
            bonus = 10 * self.combo
            arcade.draw_text(f"+{bonus}", w/2, h - 155, combo_color, 18, 
                             align="center", anchor_x="center")
        
        # Инструкции внизу
        instruction_text = "ЛКМ → ГОЛУБОЙ   |   ПКМ → РОЗОВЫЙ"
        arcade.draw_text(instruction_text, w/2, 35, (150, 150, 170), 16, 
                         align="center", anchor_x="center")
        
        # Рамка вокруг экрана
        arcade.draw_line(10, 10, w-10, 10, (50, 50, 80), 2)
        arcade.draw_line(10, h-10, w-10, h-10, (50, 50, 80), 2)
        arcade.draw_line(10, 10, 10, h-10, (50, 50, 80), 2)
        arcade.draw_line(w-10, 10, w-10, h-10, (50, 50, 80), 2)

    def on_key_press(self, symbol, modifiers):
        if symbol == arcade.key.ESCAPE:
            arcade.exit()
        elif symbol == arcade.key.F11:
            # Переключение полноэкранного режима
            self.window.fullscreen = not self.window.fullscreen

if __name__ == "__main__":
    window = arcade.Window(fullscreen=True, title=SCREEN_TITLE)
    window.set_mouse_visible(True)
    window.show_view(GameView())
    arcade.run()
