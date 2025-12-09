"""   
    @Author: smk
    @Create Time: 2025/11/22 16:40
    @Description: 主函数,运行系统
"""
import sys
from settings import *
from sprites import StickmanPlayer, Shuttlecock
from effects import EffectManager
from menu import MainMenu, SettingsMenu, HelpMenu, PauseMenu

# --- 初始化 Pygame ---
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(TITLE)
clock = pygame.time.Clock()
font_score = pygame.font.SysFont("arial", 40, bold=True)
font_msg = pygame.font.SysFont("simhei", 50, bold=True)

# --- 游戏状态枚举 ---
STATE_MENU = "menu"
STATE_SETTINGS = "settings"
STATE_HELP = "help"
STATE_SERVING = "serving"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_GAME_OVER = "game_over"

# --- 全局变量初始化 ---
game_state = STATE_MENU  # 从主菜单开始
current_server = "P1"  # P1 先发球
winner = None
current_difficulty = DEFAULT_DIFFICULTY

# 创建菜单对象
main_menu = MainMenu(screen)
settings_menu = SettingsMenu(screen)
help_menu = HelpMenu(screen)
pause_menu = PauseMenu(screen)

# 创建特效管理器
effect_manager = EffectManager()

# 创建游戏对象
player1 = StickmanPlayer(SCREEN_WIDTH // 4, FLOOR_Y, RED, True)
player2 = StickmanPlayer(SCREEN_WIDTH * 3 // 4, FLOOR_Y, BLUE, False)
ball = Shuttlecock()


# --- 辅助函数 ---

def apply_difficulty_settings():
    """应用难度设置"""
    settings = DIFFICULTY_SETTINGS[current_difficulty]
    ball.hit_speed_x = settings["hit_speed_x"]
    ball.hit_speed_y = settings["hit_speed_y"]
    ball.serve_speed_x = settings["serve_speed_x"]
    ball.serve_speed_y = settings["serve_speed_y"]
    return settings["win_score"]


def reset_game():
    """重置整个游戏状态"""
    global game_state, current_server, winner
    player1.score = 0
    player2.score = 0
    player1.rect.topleft = (SCREEN_WIDTH // 4, FLOOR_Y - PLAYER_HEIGHT)
    player2.rect.topleft = (SCREEN_WIDTH * 3 // 4, FLOOR_Y - PLAYER_HEIGHT)
    current_server = "P1"
    game_state = STATE_SERVING
    winner = None
    effect_manager.clear()  # 清除所有特效
    apply_difficulty_settings()  # 应用难度设置


def handle_hit_collision():
    """处理球拍击球检测 (使用优化后的面向对象方法)"""
    # P1 击球检测
    if player1.check_hit(ball):
        effect_manager.add_hit_effect(ball.rect.centerx, ball.rect.centery, RED)
    
    # P2 击球检测
    if player2.check_hit(ball):
        effect_manager.add_hit_effect(ball.rect.centerx, ball.rect.centery, BLUE)


def draw_text_center(text, font, color, y_offset=0):
    text_surface = font.render(text, True, color)
    rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + y_offset))
    screen.blit(text_surface, rect)


# --- 主循环 ---
running = True
win_score = apply_difficulty_settings()  # 初始化胜利分数

while running:
    # =================== 鼠标状态 ===================
    mouse_pos = pygame.mouse.get_pos()
    mouse_click = False
    
    # =================== 事件处理 ===================
    keys = pygame.key.get_pressed()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_click = True
        
        if event.type == pygame.KEYDOWN:
            # 菜单状态下的按键处理
            if game_state == STATE_MENU:
                if event.key == pygame.K_ESCAPE:
                    running = False
            
            elif game_state == STATE_SETTINGS or game_state == STATE_HELP:
                if event.key == pygame.K_ESCAPE:
                    game_state = STATE_MENU
            
            # 游戏中的暂停功能
            elif game_state == STATE_PLAYING:
                if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                    game_state = STATE_PAUSED
            
            elif game_state == STATE_PAUSED:
                if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                    game_state = STATE_PLAYING

            # R6: 发球操作
            if game_state == STATE_SERVING:
                if current_server == "P1" and event.key == pygame.K_s:
                    ball.vel_x = ball.serve_speed_x
                    ball.vel_y = ball.serve_speed_y
                    player1.swing()  # 发球也要挥拍
                    game_state = STATE_PLAYING
                elif current_server == "P2" and event.key == pygame.K_DOWN:
                    ball.vel_x = -ball.serve_speed_x
                    ball.vel_y = ball.serve_speed_y
                    player2.swing()
                    game_state = STATE_PLAYING

            # 游戏中挥拍操作
            if game_state == STATE_PLAYING:
                if event.key == pygame.K_s: player1.swing()
                if event.key == pygame.K_DOWN: player2.swing()

            # R7: 游戏结束后重启
            if game_state == STATE_GAME_OVER:
                if event.key == pygame.K_y:
                    reset_game()
                elif event.key == pygame.K_n:
                    game_state = STATE_MENU
    
    # =================== 菜单交互处理 ===================
    if game_state == STATE_MENU:
        main_menu.update(mouse_pos)
        action = main_menu.handle_click(mouse_pos, mouse_click)
        if action == "start":
            reset_game()
        elif action == "settings":
            game_state = STATE_SETTINGS
        elif action == "help":
            game_state = STATE_HELP
        elif action == "quit":
            running = False
    
    elif game_state == STATE_SETTINGS:
        settings_menu.update(mouse_pos)
        action = settings_menu.handle_click(mouse_pos, mouse_click)
        if action == "back":
            # 更新当前难度
            current_difficulty = settings_menu.current_difficulty
            apply_difficulty_settings()
            game_state = STATE_MENU
    
    elif game_state == STATE_HELP:
        help_menu.update(mouse_pos)
        action = help_menu.handle_click(mouse_pos, mouse_click)
        if action == "back":
            game_state = STATE_MENU
    
    elif game_state == STATE_PAUSED:
        pause_menu.update(mouse_pos)
        action = pause_menu.handle_click(mouse_pos, mouse_click)
        if action == "resume":
            game_state = STATE_PLAYING
        elif action == "restart":
            reset_game()
        elif action == "menu":
            game_state = STATE_MENU

    # =================== 状态更新逻辑 ===================
    if game_state == STATE_PLAYING:
        player1.update(keys)
        player2.update(keys)
        ball.update()
        handle_hit_collision()
        effect_manager.update()  # 更新特效

        # R2 & R7: 得分判定 (球落地)
        # 羽毛球规则：球落在谁的场地，对方得分。界外球算对方得分。
        # 我们简化判断：只要落地，看在哪边。
        if ball.rect.bottom >= FLOOR_Y:
            ball.rect.bottom = FLOOR_Y  # 防止穿地
            if ball.rect.centerx < SCREEN_WIDTH // 2:
                # 球落在左场，P2得分
                player2.score += 1
                current_server = "P2"  # R6: 得分方发球
                # 添加得分特效
                effect_manager.add_score_effect(
                    SCREEN_WIDTH * 3 // 4, 
                    SCREEN_HEIGHT // 2, 
                    f"+1  ({player2.score}分)", 
                    BLUE
                )
            else:
                # 球落在右场，P1得分
                player1.score += 1
                current_server = "P1"
                # 添加得分特效
                effect_manager.add_score_effect(
                    SCREEN_WIDTH // 4, 
                    SCREEN_HEIGHT // 2, 
                    f"+1  ({player1.score}分)", 
                    RED
                )

            # R7: 胜利判定（使用动态win_score）
            win_score = DIFFICULTY_SETTINGS[current_difficulty]["win_score"]
            if player1.score >= win_score:
                winner = "P1 (红方)"
                game_state = STATE_GAME_OVER
            elif player2.score >= win_score:
                winner = "P2 (蓝方)"
                game_state = STATE_GAME_OVER
            else:
                # 还没赢，进入下一次发球状态
                game_state = STATE_SERVING

    elif game_state == STATE_SERVING:
        # 发球状态下，玩家可以移动调整位置
        player1.update(keys)
        player2.update(keys)
        # 规则：发球方不能超过发球线靠近球网

        # 定义限制区域
        service_line_left_x = SCREEN_WIDTH // 2 - SERVICE_LINE_DIST
        service_line_right_x = SCREEN_WIDTH // 2 + SERVICE_LINE_DIST

        if current_server == "P1":
            # 如果是 P1 发球，他的最右边 (rect.right) 不能超过左侧发球线
            if player1.rect.right > service_line_left_x:
                player1.rect.right = service_line_left_x
        else:
            # 如果是 P2 发球，他的最左边 (rect.left) 不能小于右侧发球线
            if player2.rect.left < service_line_right_x:
                player2.rect.left = service_line_right_x
        # 球跟随发球者
        if current_server == "P1":
            ball.reset_for_serve(player1)
        else:
            ball.reset_for_serve(player2)

    # =================== 绘图渲染 ===================
    # 如果在菜单状态，直接绘制菜单
    if game_state == STATE_MENU:
        main_menu.draw()
    
    elif game_state == STATE_SETTINGS:
        # 先绘制菜单背景，再绘制设置菜单
        main_menu.draw()
        settings_menu.draw()
    
    elif game_state == STATE_HELP:
        # 先绘制菜单背景，再绘制帮助菜单
        main_menu.draw()
        help_menu.draw()
    
    else:
        # 游戏中的绘制逻辑
        screen.fill(SKY_BLUE)  # 天空

        # 画地面
        pygame.draw.rect(screen, GROUND_COLOR, (0, FLOOR_Y, SCREEN_WIDTH, SCREEN_HEIGHT - FLOOR_Y))
        # 画球网
        pygame.draw.rect(screen, NET_COLOR, (SCREEN_WIDTH // 2 - 5, SCREEN_HEIGHT - NET_HEIGHT, 10, NET_HEIGHT))
        # 左侧发球线 (细白线)
        pygame.draw.line(screen, WHITE,
                         (SCREEN_WIDTH // 2 - SERVICE_LINE_DIST, FLOOR_Y),
                         (SCREEN_WIDTH // 2 - SERVICE_LINE_DIST, FLOOR_Y - 20), 3)
        # 右侧发球线
        pygame.draw.line(screen, WHITE,
                         (SCREEN_WIDTH // 2 + SERVICE_LINE_DIST, FLOOR_Y),
                         (SCREEN_WIDTH // 2 + SERVICE_LINE_DIST, FLOOR_Y - 20), 3)
        # 画中线(装饰)
        pygame.draw.line(screen, WHITE, (SCREEN_WIDTH // 2, FLOOR_Y), (SCREEN_WIDTH // 2, SCREEN_HEIGHT), 5)

        # 画所有的精灵
        player1.draw(screen)
        player2.draw(screen)
        ball.draw(screen)
        
        # 绘制特效（在游戏元素之上）
        effect_manager.draw(screen)

        # 画UI界面 (分数和提示)
        screen.blit(font_score.render(f"P1: {player1.score}", True, RED), (50, 20))
        screen.blit(font_score.render(f"P2: {player2.score}", True, BLUE), (SCREEN_WIDTH - 180, 20))

        # 根据状态画不同的覆盖层信息
        if game_state == STATE_SERVING:
            server_color = RED if current_server == "P1" else BLUE
            key_hint = "S键" if current_server == "P1" else "下键"
            draw_text_center(f"{current_server} 发球 - 按 {key_hint} 发球", font_msg, server_color, -100)

        elif game_state == STATE_PAUSED:
            pause_menu.draw()

        elif game_state == STATE_GAME_OVER:
            s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            s.fill((0, 0, 0, 180))
            screen.blit(s, (0, 0))
            draw_text_center(f"恭喜 {winner} 获胜!", font_msg, WHITE, -50)
            draw_text_center("按 Y 重新开始, 按 N 返回菜单", font_msg, WHITE, 50)

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()
