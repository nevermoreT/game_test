"""
贪吃蛇游戏 (Snake Game)
"""
import pygame
import random
from typing import Optional
from game_center import BaseGame
from font_utils import get_chinese_font

# 游戏配置
GRID_SIZE = 20
GRID_WIDTH = 40
GRID_HEIGHT = 30
WINDOW_WIDTH = GRID_WIDTH * GRID_SIZE
WINDOW_HEIGHT = GRID_HEIGHT * GRID_SIZE

# 颜色定义
COLOR_BACKGROUND = (20, 20, 30)
COLOR_SNAKE = (50, 205, 50)
COLOR_SNAKE_HEAD = (34, 139, 34)
COLOR_FOOD = (255, 69, 0)
COLOR_TEXT = (255, 255, 255)
COLOR_GRID = (40, 40, 50)


class Snake(BaseGame):
    """贪吃蛇游戏类"""
    
    GAME_NAME = "贪吃蛇"
    
    def __init__(self, screen: pygame.Surface, clock: pygame.time.Clock):
        """初始化贪吃蛇游戏"""
        super().__init__(screen, clock)
        
        # 调整屏幕尺寸以适配游戏
        self.game_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        
        # 蛇的初始位置（身体列表，每个元素是 (x, y) 坐标）
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = (1, 0)  # 初始方向：向右
        self.next_direction = (1, 0)
        
        # 食物位置
        self.food = self._generate_food()
        
        # 游戏状态
        self.score = 0
        self.game_over = False
        self.paused = False
        
        # 字体（使用支持中文的字体）
        self.font_score = get_chinese_font(36)
        self.font_game_over = get_chinese_font(48)
        self.font_info = get_chinese_font(24)
    
    def _generate_food(self) -> tuple:
        """生成食物位置（不在蛇身上的位置）"""
        while True:
            food = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if food not in self.snake:
                return food
    
    def _handle_input(self):
        """处理用户输入"""
        keys = pygame.key.get_pressed()
        
        # 防止反向移动
        if keys[pygame.K_UP] and self.direction != (0, 1):
            self.next_direction = (0, -1)
        elif keys[pygame.K_DOWN] and self.direction != (0, -1):
            self.next_direction = (0, 1)
        elif keys[pygame.K_LEFT] and self.direction != (1, 0):
            self.next_direction = (-1, 0)
        elif keys[pygame.K_RIGHT] and self.direction != (-1, 0):
            self.next_direction = (1, 0)
        elif keys[pygame.K_SPACE]:
            self.paused = not self.paused
    
    def _update(self):
        """更新游戏状态"""
        if self.game_over or self.paused:
            return
        
        # 更新方向
        self.direction = self.next_direction
        
        # 计算新的头部位置
        head_x, head_y = self.snake[0]
        new_head = (head_x + self.direction[0], head_y + self.direction[1])
        
        # 检查碰撞
        if (new_head[0] < 0 or new_head[0] >= GRID_WIDTH or
            new_head[1] < 0 or new_head[1] >= GRID_HEIGHT or
            new_head in self.snake):
            self.game_over = True
            return
        
        # 移动蛇
        self.snake.insert(0, new_head)
        
        # 检查是否吃到食物
        if new_head == self.food:
            self.score += 10
            self.food = self._generate_food()
        else:
            # 没吃到食物，移除尾部
            self.snake.pop()
    
    def _draw(self):
        """绘制游戏画面"""
        # 清空游戏表面
        self.game_surface.fill(COLOR_BACKGROUND)
        
        # 绘制网格（可选，用于调试）
        # for x in range(0, WINDOW_WIDTH, GRID_SIZE):
        #     pygame.draw.line(self.game_surface, COLOR_GRID, (x, 0), (x, WINDOW_HEIGHT))
        # for y in range(0, WINDOW_HEIGHT, GRID_SIZE):
        #     pygame.draw.line(self.game_surface, COLOR_GRID, (0, y), (WINDOW_WIDTH, y))
        
        # 绘制食物
        food_rect = pygame.Rect(
            self.food[0] * GRID_SIZE,
            self.food[1] * GRID_SIZE,
            GRID_SIZE,
            GRID_SIZE
        )
        pygame.draw.ellipse(self.game_surface, COLOR_FOOD, food_rect)
        
        # 绘制蛇
        for i, segment in enumerate(self.snake):
            segment_rect = pygame.Rect(
                segment[0] * GRID_SIZE,
                segment[1] * GRID_SIZE,
                GRID_SIZE,
                GRID_SIZE
            )
            # 蛇头用不同颜色
            color = COLOR_SNAKE_HEAD if i == 0 else COLOR_SNAKE
            pygame.draw.rect(self.game_surface, color, segment_rect)
            pygame.draw.rect(self.game_surface, (0, 0, 0), segment_rect, 1)
        
        # 绘制分数
        score_text = self.font_score.render(f"分数: {self.score}", True, COLOR_TEXT)
        self.game_surface.blit(score_text, (10, 10))
        
        # 绘制暂停提示
        if self.paused:
            pause_text = self.font_info.render("已暂停 - 按空格继续", True, COLOR_TEXT)
            pause_rect = pause_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.game_surface.blit(pause_text, pause_rect)
        
        # 绘制游戏结束提示
        if self.game_over:
            # 半透明遮罩
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            self.game_surface.blit(overlay, (0, 0))
            
            # 游戏结束文字
            game_over_text = self.font_game_over.render("游戏结束!", True, COLOR_TEXT)
            game_over_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 30))
            self.game_surface.blit(game_over_text, game_over_rect)
            
            # 最终分数
            final_score_text = self.font_info.render(f"最终分数: {self.score}", True, COLOR_TEXT)
            final_score_rect = final_score_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 20))
            self.game_surface.blit(final_score_text, final_score_rect)
            
            # 提示信息
            hint_text = self.font_info.render("按 ESC 返回菜单，按 R 重新开始", True, COLOR_TEXT)
            hint_rect = hint_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 50))
            self.game_surface.blit(hint_text, hint_rect)
        
        # 将游戏表面缩放到屏幕大小
        scaled_surface = pygame.transform.scale(
            self.game_surface, 
            (self.screen.get_width(), self.screen.get_height())
        )
        self.screen.blit(scaled_surface, (0, 0))
    
    def run(self) -> Optional[str]:
        """运行游戏主循环"""
        while self.running:
            # 处理事件
            result = self.handle_events()
            if result == 'quit':
                return 'quit'
            
            # 处理键盘输入
            keys = pygame.key.get_pressed()
            if keys[pygame.K_r] and self.game_over:
                # 重新开始游戏
                self.__init__(self.screen, self.clock)
                continue
            
            self._handle_input()
            self._update()
            self._draw()
            
            pygame.display.flip()
            self.clock.tick(10)  # 控制游戏速度
        
        return None
