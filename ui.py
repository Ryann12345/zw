import pygame
from config import *
from font_manager import FontManager, get_font, render_text, has_chinese

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, text_color=WHITE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font = get_font(22)
        self.is_hovered = False
        
        self._cached_text = None
        self._cached_text_hover = None
        self._cache_text_surfaces()
    
    def _cache_text_surfaces(self):
        display_text = self._get_display_text()
        self._cached_text = render_text(self.font, display_text, self.text_color)
        
        hover_color = (min(c + 30, 255) for c in self.text_color)
        self._cached_text_hover = render_text(self.font, display_text, tuple(hover_color))
    
    def _get_display_text(self):
        return self.text
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            new_hovered = self.rect.collidepoint(event.pos)
            if new_hovered != self.is_hovered:
                self.is_hovered = new_hovered
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False
    
    def draw(self, screen):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 2)
        
        text_surface = self._cached_text_hover if self.is_hovered else self._cached_text
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


class CardSelector:
    def __init__(self):
        self.card_width = 130
        self.card_height = 150
        self.spacing = 20
        self.start_x = (SCREEN_WIDTH - (len(TOWER_TYPES) * self.card_width + (len(TOWER_TYPES) - 1) * self.spacing)) // 2
        self.start_y = SCREEN_HEIGHT - self.card_height - 15
        
        self.cards = []
        self.font = get_font(20)
        self.small_font = get_font(16)
        self.tiny_font = get_font(14)
        
        self._create_cards()
    
    def _create_cards(self):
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
            self._precache_card_text(card)
            self.cards.append(card)
    
    def _precache_card_text(self, card):
        config = card["config"]
        
        if has_chinese():
            name_text = config["name"]
            desc_text = config["description_short"]
        else:
            name_text = config["name_en"]
            desc_text = config["description"]
        
        card["name_surface"] = render_text(self.font, name_text, WHITE)
        card["desc_surface"] = render_text(self.tiny_font, desc_text, LIGHT_GRAY)
        card["cost_surface"] = render_text(self.small_font, f"{config['cost']}", GOLD)
        card["icon_surface"] = render_text(self.font, config["icon"], WHITE)
    
    def _get_display_name(self, config):
        if has_chinese():
            return config["name"]
        return config["name_en"]
    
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
        bg_rect = pygame.Rect(0, self.start_y - 5, SCREEN_WIDTH, self.card_height + 15)
        pygame.draw.rect(screen, (40, 40, 60), bg_rect)
        pygame.draw.line(screen, GRAY, (0, self.start_y - 5), (SCREEN_WIDTH, self.start_y - 5), 2)
        
        for card in self.cards:
            config = card["config"]
            rect = card["rect"]
            
            if card["is_hovered"]:
                bg_color = LIGHT_GRAY
                border_color = GOLD
            else:
                bg_color = GRAY
                border_color = WHITE
            
            pygame.draw.rect(screen, bg_color, rect)
            pygame.draw.rect(screen, border_color, rect, 3)
            
            color_rect = pygame.Rect(
                rect.x + 15,
                rect.y + 10,
                rect.width - 30,
                55
            )
            pygame.draw.rect(screen, config["color"], color_rect)
            pygame.draw.rect(screen, WHITE, color_rect, 1)
            
            icon_rect = card["icon_surface"].get_rect(center=color_rect.center)
            screen.blit(card["icon_surface"], icon_rect)
            
            name_rect = card["name_surface"].get_rect(centerx=rect.centerx, y=rect.y + 70)
            screen.blit(card["name_surface"], name_rect)
            
            cost_label_rect = pygame.Rect(rect.x + 15, rect.y + 95, rect.width - 30, 25)
            pygame.draw.rect(screen, (60, 60, 80), cost_label_rect)
            pygame.draw.rect(screen, GOLD, cost_label_rect, 1)
            
            cost_icon = render_text(self.small_font, "💰", GOLD)
            screen.blit(cost_icon, (cost_label_rect.x + 8, cost_label_rect.y + 2))
            screen.blit(card["cost_surface"], (cost_label_rect.x + 30, cost_label_rect.y + 2))
            
            desc_rect = card["desc_surface"].get_rect(centerx=rect.centerx, y=rect.y + 125)
            screen.blit(card["desc_surface"], desc_rect)
