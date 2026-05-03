import pygame
import sys
import os

class FontManager:
    _instance = None
    _fonts = {}
    _chinese_available = False
    _font_name = None
    
    CHINESE_FONTS = [
        ("simhei", "微软雅黑"),
        ("msyh", "微软雅黑"),
        ("simsun", "宋体"),
        ("simkai", "楷体"),
        ("mingliu", "细明体"),
    ]
    
    @classmethod
    def init(cls):
        if cls._instance is not None:
            return
        
        pygame.font.init()
        cls._instance = True
        
        available_fonts = pygame.font.get_fonts()
        
        for font_key, font_friendly in cls.CHINESE_FONTS:
            if font_key in available_fonts:
                try:
                    test_font = pygame.font.SysFont(font_key, 24)
                    test_surface = test_font.render("测试", True, (255, 255, 255))
                    if test_surface.get_width() > 0:
                        cls._font_name = font_key
                        cls._chinese_available = True
                        print(f"使用中文字体: {font_friendly} ({font_key})")
                        break
                except:
                    continue
        
        if not cls._chinese_available:
            print("警告: 未找到支持中文的字体，将使用英文显示")
            cls._font_name = None
    
    @classmethod
    def get_font(cls, size, bold=False):
        key = (size, bold)
        if key in cls._fonts:
            return cls._fonts[key]
        
        try:
            if cls._chinese_available and cls._font_name:
                font = pygame.font.SysFont(cls._font_name, size, bold=bold)
            else:
                font = pygame.font.Font(None, size)
        except:
            font = pygame.font.Font(None, size)
        
        cls._fonts[key] = font
        return font
    
    @classmethod
    def render_text(cls, font, text, color, bgcolor=None, use_chinese=True):
        if cls._chinese_available or not use_chinese:
            if bgcolor:
                return font.render(text, True, color, bgcolor)
            return font.render(text, True, color)
        else:
            if bgcolor:
                return font.render(str(text), True, color, bgcolor)
            return font.render(str(text), True, color)
    
    @classmethod
    def is_chinese_available(cls):
        return cls._chinese_available

FontManager.init()

def get_font(size, bold=False):
    return FontManager.get_font(size, bold)

def render_text(font, text, color, bgcolor=None):
    return FontManager.render_text(font, text, color, bgcolor)

def has_chinese():
    return FontManager.is_chinese_available()
