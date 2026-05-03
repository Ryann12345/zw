import pygame
import random
import math
from config import *
from towers import Tower
from enemies import Enemy
from font_manager import FontManager, get_font, render_text, has_chinese

class Game:
    def __init__(self, level=1):
        self.current_level = level
        self.level_config = LEVEL_CONFIG[level]
        
        self.resources = self.level_config["starting_resources"]
        self.lives = self.level_config["lives"]
        self.wave = 0
        self.max_waves = len(self.level_config["waves"])
        
        self.towers = []
        self.enemies = []
        self.grid = [[None for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        
        self.wave_started = False
        self.wave_in_progress = False
        self.wave_delay_timer = 0
        self.next_wave_time = 0
        self.enemy_spawn_index = 0
        self.spawn_timer = 0
        self.spawn_delay = 1000
        
        self.is_paused = False
        self.game_over = False
        self.victory = False
        
        self.font = get_font(20)
        self.small_font = get_font(16)
        self.attack_effects = []
        
        self._precache_grid_surfaces()
    
    def _precache_grid_surfaces(self):
        self.grid_surface = pygame.Surface((GRID_COLS * GRID_SIZE, GRID_ROWS * GRID_SIZE))
        
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                x = col * GRID_SIZE
                y = row * GRID_SIZE
                
                if row in PATH_ROWS:
                    color = PATH_COLOR
                else:
                    color = GRID_COLOR
                
                pygame.draw.rect(self.grid_surface, color, (x, y, GRID_SIZE, GRID_SIZE))
                pygame.draw.rect(self.grid_surface, DARK_BLUE, (x, y, GRID_SIZE, GRID_SIZE), 1)
    
    def pause(self):
        self.is_paused = True
    
    def unpause(self):
        self.is_paused = False
    
    def start_next_wave(self):
        if self.wave >= self.max_waves:
            return
        
        self.wave += 1
        self.wave_started = True
        self.wave_in_progress = True
        self.enemy_spawn_index = 0
        self.spawn_timer = 0
        
        wave_config = self.level_config["waves"][self.wave - 1]
        self.current_wave_enemies = []
        
        for enemy_type, count in wave_config["enemies"]:
            for _ in range(count):
                path_row = random.choice(PATH_ROWS)
                self.current_wave_enemies.append(Enemy(enemy_type, path_row))
        
        self.total_enemies_this_wave = len(self.current_wave_enemies)
        self.spawned_count = 0
    
    def spawn_enemies(self, dt):
        if not self.wave_in_progress or self.spawned_count >= self.total_enemies_this_wave:
            return
        
        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_delay:
            self.spawn_timer = 0
            if self.spawned_count < len(self.current_wave_enemies):
                enemy = self.current_wave_enemies[self.spawned_count]
                self.enemies.append(enemy)
                self.spawned_count += 1
    
    def is_valid_placement(self, grid_row, grid_col, selected_card):
        if grid_row < 0 or grid_row >= GRID_ROWS or grid_col < 0 or grid_col >= GRID_COLS:
            return False
        
        if self.grid[grid_row][grid_col] is not None:
            return False
        
        if selected_card == "melee":
            if grid_row not in PATH_ROWS:
                return False
        else:
            if grid_row in PATH_ROWS:
                return False
        
        return True
    
    def place_tower(self, mouse_pos, selected_card):
        if selected_card not in TOWER_TYPES:
            return False
        
        tower_config = TOWER_TYPES[selected_card]
        if self.resources < tower_config["cost"]:
            return False
        
        grid_col = (mouse_pos[0] - GRID_OFFSET_X) // GRID_SIZE
        grid_row = (mouse_pos[1] - GRID_OFFSET_Y) // GRID_SIZE
        
        if not self.is_valid_placement(grid_row, grid_col, selected_card):
            return False
        
        tower = Tower(selected_card, grid_row, grid_col)
        self.towers.append(tower)
        self.grid[grid_row][grid_col] = tower
        self.resources -= tower_config["cost"]
        
        return True
    
    def update_towers(self, current_time):
        for tower in self.towers:
            resources = tower.produce_resources(current_time)
            if resources > 0:
                self.resources += resources
            
            attack_result = tower.attack(self.enemies, current_time)
            if attack_result is not None:
                if attack_result["type"] == "single":
                    target = attack_result["target"]
                    damage = attack_result["damage"]
                    target.take_damage(damage)
                    
                    self.attack_effects.append({
                        "type": "line",
                        "start": (tower.x, tower.y),
                        "end": (target.x, target.y),
                        "color": tower.config["color"],
                        "timer": 150,
                        "max_timer": 150
                    })
                    
                    if not target.is_alive:
                        self.resources += target.reward
                
                elif attack_result["type"] == "aoe":
                    x, y = attack_result["x"], attack_result["y"]
                    radius = attack_result["radius"]
                    damage = attack_result["damage"]
                    
                    self.attack_effects.append({
                        "type": "circle",
                        "center": (x, y),
                        "radius": radius,
                        "color": tower.config["color"],
                        "timer": 200,
                        "max_timer": 200
                    })
                    
                    for enemy in self.enemies:
                        dist = math.hypot(enemy.x - x, enemy.y - y)
                        if dist <= radius:
                            enemy.take_damage(damage)
                            if not enemy.is_alive:
                                self.resources += enemy.reward
        
        towers_to_remove = []
        for tower in self.towers:
            if tower.type == "melee":
                if tower.health <= 0:
                    towers_to_remove.append(tower)
        
        for tower in towers_to_remove:
            self.towers.remove(tower)
            self.grid[tower.grid_row][tower.grid_col] = None
    
    def update_enemies(self):
        for enemy in self.enemies:
            enemy.move(self.towers)
            enemy.attack_blocking_tower(self.towers)
        
        enemies_to_remove = []
        for enemy in self.enemies:
            if not enemy.is_alive:
                if enemy.reached_end:
                    self.lives -= 1
                enemies_to_remove.append(enemy)
        
        for enemy in enemies_to_remove:
            if enemy in self.enemies:
                self.enemies.remove(enemy)
    
    def update_attack_effects(self, dt):
        effects_to_remove = []
        for effect in self.attack_effects:
            effect["timer"] -= dt
            if effect["timer"] <= 0:
                effects_to_remove.append(effect)
        
        for effect in effects_to_remove:
            self.attack_effects.remove(effect)
    
    def check_wave_end(self):
        if self.wave_in_progress and self.spawned_count >= self.total_enemies_this_wave:
            if len(self.enemies) == 0:
                self.wave_in_progress = False
                self.wave_started = False
                
                if self.wave < self.max_waves:
                    wave_config = self.level_config["waves"][self.wave]
                    self.next_wave_time = wave_config["delay"]
                    self.wave_delay_timer = 0
    
    def check_game_end(self):
        if self.lives <= 0:
            self.game_over = True
            return "defeat"
        
        if self.wave >= self.max_waves and not self.wave_in_progress and len(self.enemies) == 0:
            self.victory = True
            return "victory"
        
        return None
    
    def update(self):
        if self.is_paused:
            return None
        
        dt = 1000 / FPS
        
        if not self.wave_started and self.wave < self.max_waves:
            self.wave_delay_timer += dt
            if self.wave_delay_timer >= self.next_wave_time or self.wave == 0:
                self.start_next_wave()
        
        self.spawn_enemies(dt)
        self.update_towers(pygame.time.get_ticks())
        self.update_enemies()
        self.update_attack_effects(dt)
        self.check_wave_end()
        
        result = self.check_game_end()
        return result
    
    def draw_grid(self, screen):
        screen.blit(self.grid_surface, (GRID_OFFSET_X, GRID_OFFSET_Y))
    
    def draw_attack_effects(self, screen):
        for effect in self.attack_effects:
            progress = effect["timer"] / effect["max_timer"]
            
            if effect["type"] == "line":
                alpha = int(255 * progress)
                color = effect["color"]
                start = effect["start"]
                end = effect["end"]
                
                pygame.draw.line(screen, color, start, end, 2)
                
                if alpha > 128:
                    pygame.draw.circle(screen, WHITE, (int(end[0]), int(end[1])), 5)
            
            elif effect["type"] == "circle":
                alpha = int(128 * progress)
                color = effect["color"]
                center = effect["center"]
                radius = int(effect["radius"] * (1.2 - progress * 0.2))
                
                pygame.draw.circle(screen, color, (int(center[0]), int(center[1])), radius, 3)
    
    def _get_display_name(self, text, fallback):
        if has_chinese():
            return text
        return fallback
    
    def draw(self, screen):
        screen.fill(DARK_BLUE)
        
        self.draw_grid(screen)
        
        for tower in self.towers:
            tower.draw(screen, self.font)
        
        for enemy in self.enemies:
            enemy.draw(screen, self.small_font)
        
        self.draw_attack_effects(screen)
        
        level_name = self._get_display_name(
            self.level_config["name"], 
            self.level_config["name_en"]
        )
        level_text = render_text(self.font, f"关卡 {self.current_level}: {level_name}", True, WHITE)
        screen.blit(level_text, (500, 15))
