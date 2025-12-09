"""   
    @Author: smk
    @Create Time: 2025/12/09 20:30
    @Description: 视觉特效系统 - 粒子效果、击球特效、得分动画
"""
import pygame
import random
import math
from settings import *


class Particle:
    """单个粒子类"""
    def __init__(self, x, y, color, vel_x, vel_y, lifetime=30):
        self.x = x
        self.y = y
        self.color = color
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = random.randint(2, 6)
    
    def update(self):
        """更新粒子位置"""
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += 0.3  # 重力
        self.lifetime -= 1
        
    def draw(self, surface):
        """绘制粒子，根据生命周期调整透明度"""
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        if alpha > 0:
            # 创建临时表面用于透明度
            particle_surf = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            color_with_alpha = (*self.color[:3], alpha)
            pygame.draw.circle(particle_surf, color_with_alpha, (self.size, self.size), self.size)
            surface.blit(particle_surf, (int(self.x - self.size), int(self.y - self.size)))
    
    def is_alive(self):
        """检查粒子是否还存活"""
        return self.lifetime > 0


class ParticleSystem:
    """粒子系统管理器"""
    def __init__(self):
        self.particles = []
    
    def emit_hit_effect(self, x, y, color):
        """发射击球特效"""
        for _ in range(15):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 8)
            vel_x = math.cos(angle) * speed
            vel_y = math.sin(angle) * speed - 3  # 向上偏移
            self.particles.append(Particle(x, y, color, vel_x, vel_y, random.randint(20, 40)))
    
    def emit_score_effect(self, x, y, color):
        """发射得分特效"""
        for _ in range(30):
            angle = random.uniform(-math.pi/4, math.pi/4)  # 向上喷射
            speed = random.uniform(3, 12)
            vel_x = math.cos(angle) * speed
            vel_y = math.sin(angle) * speed - 5
            self.particles.append(Particle(x, y, color, vel_x, vel_y, random.randint(30, 60)))
    
    def update(self):
        """更新所有粒子"""
        # 更新粒子并移除死亡的粒子
        self.particles = [p for p in self.particles if p.is_alive()]
        for particle in self.particles:
            particle.update()
    
    def draw(self, surface):
        """绘制所有粒子"""
        for particle in self.particles:
            particle.draw(surface)
    
    def clear(self):
        """清除所有粒子"""
        self.particles.clear()


class ScoreAnimation:
    """得分动画类"""
    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.lifetime = 60  # 60帧 = 1秒
        self.max_lifetime = 60
        self.font = pygame.font.SysFont("simhei", 48, bold=True)
    
    def update(self):
        """更新动画"""
        self.y -= 2  # 向上飘
        self.lifetime -= 1
    
    def draw(self, surface):
        """绘制得分文字"""
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        if alpha > 0:
            # 渲染文字
            text_surf = self.font.render(self.text, True, self.color)
            # 创建带透明度的表面
            temp_surf = pygame.Surface(text_surf.get_size(), pygame.SRCALPHA)
            temp_surf.blit(text_surf, (0, 0))
            temp_surf.set_alpha(alpha)
            
            rect = temp_surf.get_rect(center=(int(self.x), int(self.y)))
            surface.blit(temp_surf, rect)
    
    def is_alive(self):
        """检查动画是否还存活"""
        return self.lifetime > 0


class HitIndicator:
    """击球指示器 - 显示"NICE!" "GREAT!" 等"""
    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.lifetime = 30
        self.max_lifetime = 30
        self.font = pygame.font.SysFont("arial", 32, bold=True)
        self.scale = 1.0
    
    def update(self):
        """更新动画"""
        self.y -= 1.5
        self.lifetime -= 1
        # 缩放效果
        if self.lifetime > self.max_lifetime * 0.7:
            self.scale = 1.0 + (self.max_lifetime - self.lifetime) * 0.05
        else:
            self.scale = max(1.0, self.scale - 0.02)
    
    def draw(self, surface):
        """绘制指示器"""
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        if alpha > 0:
            # 渲染文字并缩放
            text_surf = self.font.render(self.text, True, self.color)
            if self.scale != 1.0:
                new_size = (int(text_surf.get_width() * self.scale), 
                           int(text_surf.get_height() * self.scale))
                text_surf = pygame.transform.scale(text_surf, new_size)
            
            # 添加透明度
            temp_surf = pygame.Surface(text_surf.get_size(), pygame.SRCALPHA)
            temp_surf.blit(text_surf, (0, 0))
            temp_surf.set_alpha(alpha)
            
            rect = temp_surf.get_rect(center=(int(self.x), int(self.y)))
            surface.blit(temp_surf, rect)
    
    def is_alive(self):
        return self.lifetime > 0


class EffectManager:
    """特效管理器 - 统一管理所有特效"""
    def __init__(self):
        self.particle_system = ParticleSystem()
        self.score_animations = []
        self.hit_indicators = []
    
    def add_hit_effect(self, x, y, color):
        """添加击球特效"""
        self.particle_system.emit_hit_effect(x, y, color)
        # 添加文字提示
        self.hit_indicators.append(HitIndicator(x, y - 50, "HIT!", color))
    
    def add_score_effect(self, x, y, score_text, color):
        """添加得分特效"""
        self.particle_system.emit_score_effect(x, y, color)
        self.score_animations.append(ScoreAnimation(x, y, score_text, color))
    
    def update(self):
        """更新所有特效"""
        self.particle_system.update()
        
        # 更新并清理得分动画
        self.score_animations = [anim for anim in self.score_animations if anim.is_alive()]
        for anim in self.score_animations:
            anim.update()
        
        # 更新并清理击球指示器
        self.hit_indicators = [ind for ind in self.hit_indicators if ind.is_alive()]
        for ind in self.hit_indicators:
            ind.update()
    
    def draw(self, surface):
        """绘制所有特效"""
        self.particle_system.draw(surface)
        for anim in self.score_animations:
            anim.draw(surface)
        for ind in self.hit_indicators:
            ind.draw(surface)
    
    def clear(self):
        """清除所有特效"""
        self.particle_system.clear()
        self.score_animations.clear()
        self.hit_indicators.clear()
