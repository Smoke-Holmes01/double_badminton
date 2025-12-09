"""   
    @Author: smk
    @Create Time: 2025/12/09 20:30
    @Description: 游戏菜单系统 - 主菜单、设置菜单、暂停菜单
"""
import pygame
from settings import *


class Button:
    """按钮类"""
    def __init__(self, x, y, width, height, text, font):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.is_hovered = False
        
    def update(self, mouse_pos):
        """更新按钮状态（是否悬停）"""
        self.is_hovered = self.rect.collidepoint(mouse_pos)
    
    def draw(self, surface):
        """绘制按钮"""
        color = BUTTON_HOVER_COLOR if self.is_hovered else BUTTON_COLOR
        
        # 绘制按钮背景（圆角矩形）
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.rect, 3, border_radius=10)
        
        # 绘制按钮文字
        text_surf = self.font.render(self.text, True, BUTTON_TEXT_COLOR)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
        
        # 如果悬停，添加发光效果
        if self.is_hovered:
            glow_surf = pygame.Surface((self.rect.width + 10, self.rect.height + 10), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (*BUTTON_HOVER_COLOR, 50), 
                           glow_surf.get_rect(), border_radius=15)
            surface.blit(glow_surf, (self.rect.x - 5, self.rect.y - 5))
    
    def is_clicked(self, mouse_pos, mouse_click):
        """检查按钮是否被点击"""
        return self.is_hovered and mouse_click


class MainMenu:
    """主菜单"""
    def __init__(self, screen):
        self.screen = screen
        self.font_title = pygame.font.SysFont("simhei", 72, bold=True)
        self.font_button = pygame.font.SysFont("simhei", 36, bold=True)
        self.font_subtitle = pygame.font.SysFont("simhei", 24)
        
        # 创建按钮
        center_x = SCREEN_WIDTH // 2
        start_y = SCREEN_HEIGHT // 2
        spacing = 80
        
        self.buttons = {
            "start": Button(center_x - BUTTON_WIDTH // 2, start_y - spacing, 
                          BUTTON_WIDTH, BUTTON_HEIGHT, "开始游戏", self.font_button),
            "settings": Button(center_x - BUTTON_WIDTH // 2, start_y, 
                             BUTTON_WIDTH, BUTTON_HEIGHT, "游戏设置", self.font_button),
            "help": Button(center_x - BUTTON_WIDTH // 2, start_y + spacing, 
                         BUTTON_WIDTH, BUTTON_HEIGHT, "操作说明", self.font_button),
            "quit": Button(center_x - BUTTON_WIDTH // 2, start_y + spacing * 2, 
                         BUTTON_WIDTH, BUTTON_HEIGHT, "退出游戏", self.font_button)
        }
    
    def update(self, mouse_pos):
        """更新菜单"""
        for button in self.buttons.values():
            button.update(mouse_pos)
    
    def draw(self):
        """绘制主菜单"""
        # 背景渐变
        for y in range(SCREEN_HEIGHT):
            color_ratio = y / SCREEN_HEIGHT
            color = (
                int(135 * (1 - color_ratio) + 70 * color_ratio),
                int(206 * (1 - color_ratio) + 130 * color_ratio),
                int(235 * (1 - color_ratio) + 180 * color_ratio)
            )
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
        
        # 标题
        title_surf = self.font_title.render("🏸 火柴人羽毛球", True, WHITE)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 150))
        
        # 添加标题阴影
        shadow_surf = self.font_title.render("🏸 火柴人羽毛球", True, (50, 50, 50))
        shadow_rect = shadow_surf.get_rect(center=(SCREEN_WIDTH // 2 + 3, 153))
        self.screen.blit(shadow_surf, shadow_rect)
        self.screen.blit(title_surf, title_rect)
        
        # 副标题
        subtitle_surf = self.font_subtitle.render("Python Badminton Game", True, WHITE)
        subtitle_rect = subtitle_surf.get_rect(center=(SCREEN_WIDTH // 2, 220))
        self.screen.blit(subtitle_surf, subtitle_rect)
        
        # 绘制按钮
        for button in self.buttons.values():
            button.draw(self.screen)
        
        # 版权信息
        version_surf = self.font_subtitle.render("v1.0 - Made by SMK", True, WHITE)
        version_rect = version_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        self.screen.blit(version_surf, version_rect)
    
    def handle_click(self, mouse_pos, mouse_click):
        """处理按钮点击"""
        if self.buttons["start"].is_clicked(mouse_pos, mouse_click):
            return "start"
        elif self.buttons["settings"].is_clicked(mouse_pos, mouse_click):
            return "settings"
        elif self.buttons["help"].is_clicked(mouse_pos, mouse_click):
            return "help"
        elif self.buttons["quit"].is_clicked(mouse_pos, mouse_click):
            return "quit"
        return None


class SettingsMenu:
    """设置菜单"""
    def __init__(self, screen):
        self.screen = screen
        self.font_title = pygame.font.SysFont("simhei", 48, bold=True)
        self.font_text = pygame.font.SysFont("simhei", 32)
        self.font_button = pygame.font.SysFont("simhei", 28)
        
        # 当前选中的难度
        self.current_difficulty = DEFAULT_DIFFICULTY
        
        # 创建难度选择按钮
        center_x = SCREEN_WIDTH // 2
        start_y = 250
        spacing = 90
        
        self.difficulty_buttons = {
            DIFFICULTY_EASY: Button(center_x - BUTTON_WIDTH // 2, start_y, 
                                   BUTTON_WIDTH, BUTTON_HEIGHT, 
                                   f"难度: {DIFFICULTY_EASY}", self.font_button),
            DIFFICULTY_NORMAL: Button(center_x - BUTTON_WIDTH // 2, start_y + spacing, 
                                     BUTTON_WIDTH, BUTTON_HEIGHT, 
                                     f"难度: {DIFFICULTY_NORMAL}", self.font_button),
            DIFFICULTY_HARD: Button(center_x - BUTTON_WIDTH // 2, start_y + spacing * 2, 
                                   BUTTON_WIDTH, BUTTON_HEIGHT, 
                                   f"难度: {DIFFICULTY_HARD}", self.font_button)
        }
        
        # 返回按钮
        self.back_button = Button(center_x - BUTTON_WIDTH // 2, start_y + spacing * 3.5, 
                                 BUTTON_WIDTH, BUTTON_HEIGHT, "返回", self.font_button)
    
    def update(self, mouse_pos):
        """更新设置菜单"""
        for button in self.difficulty_buttons.values():
            button.update(mouse_pos)
        self.back_button.update(mouse_pos)
    
    def draw(self):
        """绘制设置菜单"""
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        # 标题
        title_surf = self.font_title.render("游戏设置", True, WHITE)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 120))
        self.screen.blit(title_surf, title_rect)
        
        # 当前选择提示
        current_text = f"当前难度: {self.current_difficulty}"
        current_surf = self.font_text.render(current_text, True, (100, 255, 100))
        current_rect = current_surf.get_rect(center=(SCREEN_WIDTH // 2, 180))
        self.screen.blit(current_surf, current_rect)
        
        # 绘制难度按钮
        for difficulty, button in self.difficulty_buttons.items():
            # 如果是当前选中的难度，高亮显示
            if difficulty == self.current_difficulty:
                # 绘制选中标记
                check_surf = self.font_text.render("✓", True, (0, 255, 0))
                check_rect = check_surf.get_rect(center=(button.rect.left - 30, button.rect.centery))
                self.screen.blit(check_surf, check_rect)
            button.draw(self.screen)
        
        # 绘制返回按钮
        self.back_button.draw(self.screen)
        
        # 难度说明
        difficulty_info = DIFFICULTY_SETTINGS[self.current_difficulty]
        info_texts = [
            f"胜利分数: {difficulty_info['win_score']}分",
            f"击球速度: {difficulty_info['hit_speed_x']} / {-difficulty_info['hit_speed_y']}",
            f"发球速度: {difficulty_info['serve_speed_x']} / {-difficulty_info['serve_speed_y']}"
        ]
        
        y_offset = 490
        for text in info_texts:
            info_surf = self.font_text.render(text, True, (200, 200, 200))
            info_rect = info_surf.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(info_surf, info_rect)
            y_offset += 35
    
    def handle_click(self, mouse_pos, mouse_click):
        """处理设置菜单点击"""
        if not mouse_click:
            return None
        
        # 检查难度按钮
        for difficulty, button in self.difficulty_buttons.items():
            if button.is_clicked(mouse_pos, mouse_click):
                self.current_difficulty = difficulty
                return None
        
        # 检查返回按钮
        if self.back_button.is_clicked(mouse_pos, mouse_click):
            return "back"
        
        return None


class HelpMenu:
    """操作说明菜单"""
    def __init__(self, screen):
        self.screen = screen
        self.font_title = pygame.font.SysFont("simhei", 48, bold=True)
        self.font_text = pygame.font.SysFont("simhei", 24)
        self.font_button = pygame.font.SysFont("simhei", 28)
        
        # 返回按钮
        center_x = SCREEN_WIDTH // 2
        self.back_button = Button(center_x - BUTTON_WIDTH // 2, SCREEN_HEIGHT - 100, 
                                 BUTTON_WIDTH, BUTTON_HEIGHT, "返回", self.font_button)
    
    def update(self, mouse_pos):
        """更新帮助菜单"""
        self.back_button.update(mouse_pos)
    
    def draw(self):
        """绘制帮助菜单"""
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        # 标题
        title_surf = self.font_title.render("操作说明", True, WHITE)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(title_surf, title_rect)
        
        # 操作说明内容
        instructions = [
            "【玩家1 (红方) 操作】",
            "  移动: A / D 键",
            "  跳跃: W 键",
            "  击球/发球: S 键",
            "",
            "【玩家2 (蓝方) 操作】",
            "  移动: ← / → 键",
            "  跳跃: ↑ 键",
            "  击球/发球: ↓ 键",
            "",
            "【系统快捷键】",
            "  暂停/继续: P 键",
            "  游戏结束后重新开始: Y 键",
            "  游戏结束后退出: N 键",
            "",
            "【游戏规则】",
            "  • 球落地后，对方得分",
            "  • 得分方获得发球权",
            "  • 发球时不能越过发球线（白线）",
            "  • 达到目标分数即可获胜"
        ]
        
        y_offset = 140
        for line in instructions:
            if line.startswith("【"):
                # 标题行使用不同颜色
                color = (255, 200, 100)
            else:
                color = WHITE
            
            text_surf = self.font_text.render(line, True, color)
            text_rect = text_surf.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text_surf, text_rect)
            y_offset += 26
        
        # 绘制返回按钮
        self.back_button.draw(self.screen)
    
    def handle_click(self, mouse_pos, mouse_click):
        """处理帮助菜单点击"""
        if self.back_button.is_clicked(mouse_pos, mouse_click):
            return "back"
        return None


class PauseMenu:
    """暂停菜单"""
    def __init__(self, screen):
        self.screen = screen
        self.font_title = pygame.font.SysFont("simhei", 56, bold=True)
        self.font_button = pygame.font.SysFont("simhei", 32)
        
        # 创建按钮
        center_x = SCREEN_WIDTH // 2
        start_y = SCREEN_HEIGHT // 2
        spacing = 80
        
        self.buttons = {
            "resume": Button(center_x - BUTTON_WIDTH // 2, start_y - spacing, 
                           BUTTON_WIDTH, BUTTON_HEIGHT, "继续游戏", self.font_button),
            "restart": Button(center_x - BUTTON_WIDTH // 2, start_y, 
                            BUTTON_WIDTH, BUTTON_HEIGHT, "重新开始", self.font_button),
            "menu": Button(center_x - BUTTON_WIDTH // 2, start_y + spacing, 
                         BUTTON_WIDTH, BUTTON_HEIGHT, "返回主菜单", self.font_button)
        }
    
    def update(self, mouse_pos):
        """更新暂停菜单"""
        for button in self.buttons.values():
            button.update(mouse_pos)
    
    def draw(self):
        """绘制暂停菜单"""
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        # 标题
        title_surf = self.font_title.render("游戏暂停", True, WHITE)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 150))
        self.screen.blit(title_surf, title_rect)
        
        # 绘制按钮
        for button in self.buttons.values():
            button.draw(self.screen)
    
    def handle_click(self, mouse_pos, mouse_click):
        """处理暂停菜单点击"""
        if self.buttons["resume"].is_clicked(mouse_pos, mouse_click):
            return "resume"
        elif self.buttons["restart"].is_clicked(mouse_pos, mouse_click):
            return "restart"
        elif self.buttons["menu"].is_clicked(mouse_pos, mouse_click):
            return "menu"
        return None
