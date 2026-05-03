import pygame
import math
from config import *

class Tower:
    def __init__(self, tower_type, grid_row, grid_col):
        self.type = tower_type
        self.config = TOWER_TYPES[tower_type]
        self.grid_row = grid_row
        self.grid_col = grid_col
        self.x = GRID_OFFSET_X + grid_col * GRID_SIZE + GRID_SIZE // 2
        self.y = GRID_OFFSET_Y + grid_row * GRID_SIZE + GRID_SIZE // 2
        self.radius = GRID_SIZE // 2 - 5
        
        self.max_health = self.config.get("max_health", 100)
        self.health = self.max_health
        self.last_action_time = pygame.time.get_ticks()
        self.is_placed = True
        self.target = None
        self.attack_animation = False
        self.attack_timer = 0
        
    def get_grid_pos(self):
        return (self.grid_row, self.grid_col)
    
    def get_attack_range(self):
        return self.config.get("range", 0)
    
    def can_attack(self, current_time):
        if self.type == "resource":
            return False
        cooldown = self.config.get("cooldown", 1000)
        return current_time - self.last_action_time >= cooldown
    
    def can_produce(self, current_time):
        if self.type != "resource":
            return False
        interval = self.config.get("production_interval", 3000)
        return current_time - self.last_action_time >= interval
    
    def attack(self, enemies, current_time):
        if self.type == "resource":
            return None
        
        if not self.can_attack(current_time):
            return None
        
        in_range_enemies = []
        for enemy in enemies:
            distance = math.hypot(enemy.x - self.x, enemy.y - self.y)
            if distance <= self.get_attack_range():
                in_range_enemies.append((distance, enemy))
        
        if not in_range_enemies:
            return None
        
        in_range_enemies.sort(key=lambda x: x[0])
        closest_enemy = in_range_enemies[0][1]
        
        self.last_action_time = current_time
        self.attack_animation = True
        self.attack_timer = 200
        
        damage = self.config.get("damage", 0)
        if self.type == "aoe":
            return {
                "type": "aoe",
                "target": closest_enemy,
                "damage": damage,
                "radius": self.config.get("aoe_radius", 80),
                "x": closest_enemy.x,
                "y": closest_enemy.y
            }
        else:
            return {
                "type": "single",
                "target": closest_enemy,
                "damage": damage
            }
    
    def produce_resources(self, current_time):
        if self.type != "resource":
            return 0
        
        if self.can_produce(current_time):
            self.last_action_time = current_time
            return self.config.get("production_rate", 0)
        return 0
    
    def take_damage(self, damage):
        if self.type == "melee":
            self.health -= damage
            if self.health <= 0:
                return True
        return False
    
    def update(self, dt):
        if self.attack_animation:
            self.attack_timer -= dt
            if self.attack_timer <= 0:
                self.attack_animation = False
    
    def draw(self, screen, font):
        pygame.draw.circle(screen, self.config["color"], (self.x, self.y), self.radius)
        
        if self.attack_animation:
            pygame.draw.circle(screen, WHITE, (self.x, self.y), self.radius + 5, 3)
        
        if self.type != "resource":
            pygame.draw.circle(screen, (255, 255, 255, 30), (self.x, self.y), self.get_attack_range(), 1)
        
        if self.type == "melee" and self.health < self.max_health:
            bar_width = 40
            bar_height = 6
            bar_x = self.x - bar_width // 2
            bar_y = self.y - self.radius - 15
            
            pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
            health_ratio = self.health / self.max_health
            pygame.draw.rect(screen, GREEN, (bar_x, bar_y, bar_width * health_ratio, bar_height))
            
        icon_text = font.render(self.config["icon"], True, WHITE)
        icon_rect = icon_text.get_rect(center=(self.x, self.y))
        screen.blit(icon_text, icon_rect)
        
        name_text = font.render(self.config["name"][:2], True, WHITE)
        name_rect = name_text.get_rect(center=(self.x, self.y + self.radius + 10))
        screen.blit(name_text, name_rect)
