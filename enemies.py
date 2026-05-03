import pygame
from config import *
from font_manager import FontManager, get_font, render_text, has_chinese

class Enemy:
    def __init__(self, enemy_type, path_row):
        self.type = enemy_type
        self.config = ENEMY_TYPES[enemy_type]
        self.path_row = path_row
        
        self.max_health = self.config["health"]
        self.health = self.max_health
        self.shield = self.config["shield"]
        self.max_shield = self.shield
        self.speed = self.config["speed"]
        self.reward = self.config["reward"]
        self.color = self.config["color"]
        
        self.row_y = GRID_OFFSET_Y + path_row * GRID_SIZE + GRID_SIZE // 2
        self.x = SCREEN_WIDTH + 30
        self.y = self.row_y
        self.radius = 18
        
        self.is_alive = True
        self.reached_end = False
        self.blocked_by = None
        
        self._name_surface = None
        self._precache_surfaces()
    
    def _precache_surfaces(self):
        font = get_font(16)
        
        if has_chinese():
            name_text = self.config["name"][:1]
        else:
            name_text = self.config["name_en"][:1]
        
        self._name_surface = render_text(font, name_text, WHITE)
    
    def move(self, towers):
        if not self.is_alive or self.reached_end:
            return
        
        is_blocked = False
        for tower in towers:
            if tower.type == "melee" and tower.is_placed:
                if tower.grid_row == self.path_row:
                    tower_center_x = GRID_OFFSET_X + tower.grid_col * GRID_SIZE + GRID_SIZE // 2
                    distance = abs(self.x - tower_center_x)
                    if distance < GRID_SIZE and self.x > tower_center_x:
                        is_blocked = True
                        self.blocked_by = tower
                        break
        
        if is_blocked and self.blocked_by:
            return
        
        self.blocked_by = None
        self.x -= self.speed
        
        if self.x < GRID_OFFSET_X - self.radius:
            self.reached_end = True
            self.is_alive = False
    
    def take_damage(self, damage):
        if self.shield > 0:
            if damage <= self.shield:
                self.shield -= damage
                return False
            else:
                remaining_damage = damage - self.shield
                self.shield = 0
                self.health -= remaining_damage
        else:
            self.health -= damage
        
        if self.health <= 0:
            self.is_alive = False
            return True
        return False
    
    def attack_blocking_tower(self, towers):
        if self.blocked_by and self.blocked_by.type == "melee":
            damage = 10
            return self.blocked_by.take_damage(damage)
        return False
    
    def draw(self, screen, font):
        if not self.is_alive:
            return
        
        x_int = int(self.x)
        y_int = int(self.y)
        
        pygame.draw.circle(screen, self.color, (x_int, y_int), self.radius)
        pygame.draw.circle(screen, WHITE, (x_int, y_int), self.radius, 2)
        
        if self.max_shield > 0:
            shield_ratio = self.shield / self.max_shield if self.max_shield > 0 else 0
            bar_width = 36
            bar_height = 4
            bar_x = x_int - bar_width // 2
            bar_y = y_int - self.radius - 20
            
            pygame.draw.rect(screen, GRAY, (bar_x, bar_y, bar_width, bar_height))
            pygame.draw.rect(screen, BLUE, (bar_x, bar_y, bar_width * shield_ratio, bar_height))
        
        health_ratio = self.health / self.max_health
        bar_width = 36
        bar_height = 5
        bar_x = x_int - bar_width // 2
        bar_y = y_int - self.radius - 14
        
        pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(screen, GREEN, (bar_x, bar_y, bar_width * health_ratio, bar_height))
        
        name_rect = self._name_surface.get_rect(center=(x_int, y_int))
        screen.blit(self._name_surface, name_rect)
