import pygame
from config import *

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, text_color=WHITE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font = pygame.font.Font(None, 28)
        self.is_hovered = False
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False
    
    def draw(self, screen):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 2)
        
        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


class CardSelector:
    def __init__(self):
        self.card_width = 100
        self.card_height = 120
        self.spacing = 15
        self.start_x = (SCREEN_WIDTH - (len(TOWER_TYPES) * self.card_width + (len(TOWER_TYPES) - 1) * self.spacing)) // 2
        self.start_y = SCREEN_HEIGHT - self.card_height - 20
        
        self.cards = []
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)
        
        for i, (tower_type, config) in enumerate(TOWER_TYPES.items()):
            card = {
                "type": tower_type,
                "config": config,
                "rect": pygame.Rect(
                    self.start_x + i * (self.card_width + self.spacing),
                    self.start_y,
                    self.card_width,
                    self.card_height
                ),
                "is_hovered": False
            }
            self.cards.append(card)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            for card in self.cards:
                card["is_hovered"] = card["rect"].collidepoint(event.pos)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            for card in self.cards:
                if card["rect"].collidepoint(event.pos):
                    return card["type"]
        
        return None
    
    def draw(self, screen):
        for card in self.cards:
            config = card["config"]
            rect = card["rect"]
            
            if card["is_hovered"]:
                pygame.draw.rect(screen, LIGHT_GRAY, rect)
            else:
                pygame.draw.rect(screen, GRAY, rect)
            
            pygame.draw.rect(screen, WHITE, rect, 2)
            
            color_rect = pygame.Rect(
                rect.x + 10,
                rect.y + 10,
                rect.width - 20,
                50
            )
            pygame.draw.rect(screen, config["color"], color_rect)
            pygame.draw.rect(screen, WHITE, color_rect, 1)
            
            icon_text = self.font.render(config["icon"], True, WHITE)
            icon_rect = icon_text.get_rect(center=color_rect.center)
            screen.blit(icon_text, icon_rect)
            
            name_text = self.font.render(config["name"], True, WHITE)
            name_rect = name_text.get_rect(centerx=rect.centerx, y=rect.y + 70)
            screen.blit(name_text, name_rect)
            
            cost_text = self.small_font.render(f"成本: {config['cost']}", True, GOLD)
            cost_rect = cost_text.get_rect(centerx=rect.centerx, y=rect.y + 95)
            screen.blit(cost_text, cost_rect)
            
            desc_text = self.small_font.render(config["description"][:12], True, LIGHT_GRAY)
            desc_rect = desc_text.get_rect(centerx=rect.centerx, y=rect.y + 112)
            screen.blit(desc_text, desc_rect)
