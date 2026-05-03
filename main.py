import pygame
import sys
from config import *
from game import Game
from ui import Button, CardSelector
from font_manager import FontManager, get_font, render_text, has_chinese

class TowerDefenseGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("星际防线 - Tower Defense")
        self.clock = pygame.time.Clock()
        
        self.font = get_font(36)
        self.large_font = get_font(72)
        self.small_font = get_font(24)
        
        self.overlay_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.overlay_surface.set_alpha(160)
        self.overlay_surface.fill(BLACK)
        
        self.game_state = "menu"
        self.game = Game()
        self.card_selector = CardSelector()
        self.selected_card = None
        
        self._create_buttons()
        self.fps_display = 0
        self.fps_counter = 0
        self.fps_timer = 0
    
    def _create_buttons(self):
        self.pause_button = Button(SCREEN_WIDTH - 120, 10, 100, 40, "暂停", GRAY, LIGHT_GRAY)
        self.restart_button = Button(SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2, 160, 50, "重新开始", GREEN, LIGHT_GREEN)
        self.menu_button = Button(SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 + 70, 160, 50, "返回菜单", GRAY, LIGHT_GRAY)
        self.start_button = Button(SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 - 50, 160, 50, "开始游戏", GREEN, LIGHT_GREEN)
        
        self.level_buttons = []
        self._create_level_buttons()
    
    def _create_level_buttons(self):
        levels = 3
        cols = 3
        start_x = SCREEN_WIDTH // 2 - (cols * 120) // 2 + 40
        start_y = SCREEN_HEIGHT // 2 - 100
        
        for i in range(levels):
            row = i // cols
            col = i % cols
            x = start_x + col * 120
            y = start_y + row * 100
            btn = Button(x, y, 80, 60, f"关卡 {i+1}", GREEN, LIGHT_GREEN)
            btn.level = i + 1
            self.level_buttons.append(btn)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if self.game_state == "menu":
                if self.start_button.handle_event(event):
                    self.game_state = "level_select"
                for btn in self.level_buttons:
                    if btn.handle_event(event):
                        self.start_level(btn.level)
            
            elif self.game_state == "level_select":
                for btn in self.level_buttons:
                    if btn.handle_event(event):
                        self.start_level(btn.level)
                if self.menu_button.handle_event(event):
                    self.game_state = "menu"
            
            elif self.game_state == "playing":
                if self.pause_button.handle_event(event):
                    self.game_state = "paused"
                    self.game.pause()
                
                card_selection = self.card_selector.handle_event(event)
                if card_selection is not None:
                    self.selected_card = card_selection
                
                if event.type == pygame.MOUSEBUTTONDOWN and self.selected_card is not None:
                    mouse_pos = pygame.mouse.get_pos()
                    if self.game.place_tower(mouse_pos, self.selected_card):
                        self.selected_card = None
            
            elif self.game_state == "paused":
                if self.pause_button.handle_event(event):
                    self.game_state = "playing"
                    self.game.unpause()
                if self.restart_button.handle_event(event):
                    self.restart_game()
                if self.menu_button.handle_event(event):
                    self.game_state = "menu"
            
            elif self.game_state in ["victory", "defeat"]:
                if self.restart_button.handle_event(event):
                    self.restart_game()
                if self.menu_button.handle_event(event):
                    self.game_state = "menu"
    
    def start_level(self, level):
        self.game = Game(level)
        self.game_state = "playing"
        self.selected_card = None
    
    def restart_game(self):
        self.game = Game(self.game.current_level)
        self.game_state = "playing"
        self.selected_card = None
    
    def update(self):
        if self.game_state == "playing":
            result = self.game.update()
            if result == "victory":
                self.game_state = "victory"
            elif result == "defeat":
                self.game_state = "defeat"
    
    def _get_display_name(self, text, fallback):
        if has_chinese():
            return text
        return fallback
    
    def draw_menu(self):
        self.screen.fill(DARK_BLUE)
        
        title_text = self._get_display_name("星际防线", "Star Defense")
        title = render_text(self.large_font, title_text, GOLD)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, SCREEN_HEIGHT // 2 - 180))
        
        subtitle_text = self._get_display_name("横版格子塔防", "Tower Defense")
        subtitle = render_text(self.font, subtitle_text, WHITE)
        self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, SCREEN_HEIGHT // 2 - 100))
        
        self.start_button.draw(self.screen)
    
    def draw_level_select(self):
        self.screen.fill(DARK_BLUE)
        
        title_text = self._get_display_name("选择关卡", "Select Level")
        title = render_text(self.large_font, title_text, GOLD)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 80))
        
        for btn in self.level_buttons:
            btn.draw(self.screen)
        
        self.menu_button.draw(self.screen)
    
    def draw_game(self):
        self.game.draw(self.screen)
        self.card_selector.draw(self.screen)
        self.pause_button.draw(self.screen)
        
        resources_label = self._get_display_name("资源", "Gold")
        resources_text = render_text(self.small_font, f"{resources_label}: {self.game.resources}", GOLD)
        self.screen.blit(resources_text, (20, 15))
        
        wave_label = self._get_display_name("波次", "Wave")
        wave_text = render_text(self.small_font, f"{wave_label}: {self.game.wave}/{self.game.max_waves}", WHITE)
        self.screen.blit(wave_text, (180, 15))
        
        lives_label = self._get_display_name("生命", "Lives")
        lives_text = render_text(self.small_font, f"{lives_label}: {self.game.lives}", RED)
        self.screen.blit(lives_text, (350, 15))
        
        if self.selected_card is not None:
            mouse_pos = pygame.mouse.get_pos()
            s = pygame.Surface((40, 40), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 255, 255, 100), (20, 20), 20)
            self.screen.blit(s, (mouse_pos[0] - 20, mouse_pos[1] - 20))
    
    def draw_paused(self):
        self.draw_game()
        self.screen.blit(self.overlay_surface, (0, 0))
        
        pause_text = self._get_display_name("游戏暂停", "Paused")
        pause_surface = render_text(self.large_font, pause_text, WHITE)
        self.screen.blit(pause_surface, (SCREEN_WIDTH // 2 - pause_surface.get_width() // 2, SCREEN_HEIGHT // 2 - 150))
        
        self.pause_button.draw(self.screen)
        self.restart_button.draw(self.screen)
        self.menu_button.draw(self.screen)
    
    def draw_victory(self):
        self.draw_game()
        self.screen.blit(self.overlay_surface, (0, 0))
        
        victory_text = self._get_display_name("胜利！", "Victory!")
        victory_surface = render_text(self.large_font, victory_text, GOLD)
        self.screen.blit(victory_surface, (SCREEN_WIDTH // 2 - victory_surface.get_width() // 2, SCREEN_HEIGHT // 2 - 150))
        
        self.restart_button.draw(self.screen)
        self.menu_button.draw(self.screen)
    
    def draw_defeat(self):
        self.draw_game()
        self.screen.blit(self.overlay_surface, (0, 0))
        
        defeat_text = self._get_display_name("防线被突破！", "Defeated!")
        defeat_surface = render_text(self.large_font, defeat_text, RED)
        self.screen.blit(defeat_surface, (SCREEN_WIDTH // 2 - defeat_surface.get_width() // 2, SCREEN_HEIGHT // 2 - 150))
        
        self.restart_button.draw(self.screen)
        self.menu_button.draw(self.screen)
    
    def draw(self):
        if self.game_state == "menu":
            self.draw_menu()
        elif self.game_state == "level_select":
            self.draw_level_select()
        elif self.game_state == "playing":
            self.draw_game()
        elif self.game_state == "paused":
            self.draw_paused()
        elif self.game_state == "victory":
            self.draw_victory()
        elif self.game_state == "defeat":
            self.draw_defeat()
        
        pygame.display.flip()
    
    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

if __name__ == "__main__":
    game = TowerDefenseGame()
    game.run()
