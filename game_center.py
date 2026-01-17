"""
游戏中心核心模块
负责游戏注册、菜单显示和游戏切换
"""
import pygame
import os
import importlib
import inspect
import sys
from typing import Dict, Type, Optional
from font_utils import get_chinese_font

# 游戏界面尺寸
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# 颜色定义
COLOR_BACKGROUND = (30, 30, 40)
COLOR_TEXT = (255, 255, 255)
COLOR_BUTTON = (70, 130, 180)
COLOR_BUTTON_HOVER = (100, 160, 210)
COLOR_BUTTON_TEXT = (255, 255, 255)
COLOR_TITLE = (135, 206, 250)


class GameCenter:
    """游戏中心主类"""
    
    def __init__(self):
        """初始化游戏中心"""
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("游戏中心 - Game Center")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # 注册的游戏字典 {游戏名称: 游戏类}
        self.games: Dict[str, Type] = {}
        
        # 当前运行的游戏实例
        self.current_game = None
        
        # 当前状态：'menu' 或 'game'
        self.state = 'menu'
        
        # 加载所有游戏模块
        self._load_games()
        
        # 初始化字体（使用支持中文的字体）
        self.font_title = get_chinese_font(48)
        self.font_button = get_chinese_font(32)
        self.font_info = get_chinese_font(24)
    
    def _load_games(self):
        """扫描并加载所有游戏模块"""
        games_dir = os.path.join(os.path.dirname(__file__), 'games')
        
        # 如果 games 目录不存在，创建它
        if not os.path.exists(games_dir):
            os.makedirs(games_dir)
            return
        
        # 扫描 games 目录下的所有 Python 文件
        for filename in os.listdir(games_dir):
            if filename.endswith('.py') and filename != '__init__.py':
                module_name = filename[:-3]  # 去掉 .py 后缀
                try:
                    # 动态导入模块
                    module = importlib.import_module(f'games.{module_name}')
                    
                    # 查找模块中的游戏类（继承自 BaseGame 的类）
                    for name, obj in inspect.getmembers(module, inspect.isclass):
                        if (name != 'BaseGame' and 
                            issubclass(obj, BaseGame) and 
                            obj.__module__ == module.__name__):
                            # 获取游戏的显示名称
                            game_name = getattr(obj, 'GAME_NAME', name)
                            self.games[game_name] = obj
                            try:
                                print(f"已加载游戏: {game_name}")
                            except UnicodeEncodeError:
                                print(f"已加载游戏: {game_name.encode('utf-8', errors='ignore').decode('utf-8')}")
                except Exception as e:
                    try:
                        print(f"加载游戏模块 {module_name} 时出错: {e}")
                    except UnicodeEncodeError:
                        error_msg = str(e).encode('utf-8', errors='ignore').decode('utf-8')
                        print(f"加载游戏模块 {module_name} 时出错: {error_msg}")
    
    def run(self):
        """运行游戏中心主循环"""
        while self.running:
            if self.state == 'menu':
                self._handle_menu_events()
                self._draw_menu()
            elif self.state == 'game':
                if self.current_game:
                    # 运行当前游戏
                    game_result = self.current_game.run()
                    # 游戏返回后，回到菜单
                    if game_result == 'quit' or game_result is None:
                        self.state = 'menu'
                        self.current_game = None
                else:
                    self.state = 'menu'
            
            pygame.display.flip()
            self.clock.tick(FPS)
    
    def _handle_menu_events(self):
        """处理菜单界面事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # 左键点击
                    self._handle_menu_click(event.pos)
    
    def _handle_menu_click(self, pos):
        """处理菜单点击事件"""
        x, y = pos
        button_height = 60
        button_spacing = 20
        start_y = 200
        
        # 计算按钮位置
        for i, (game_name, game_class) in enumerate(self.games.items()):
            button_y = start_y + i * (button_height + button_spacing)
            button_rect = pygame.Rect(200, button_y, 400, button_height)
            
            if button_rect.collidepoint(x, y):
                # 启动选中的游戏
                self._start_game(game_name, game_class)
                break
    
    def _start_game(self, game_name: str, game_class: Type):
        """启动指定游戏"""
        try:
            # 对于卡牌Roguelike游戏，使用更大的屏幕尺寸
            if game_name == "卡牌Roguelike":
                from games.card_roguelike import SCREEN_WIDTH, SCREEN_HEIGHT
                game_screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
                self.current_game = game_class(game_screen, self.clock)
            else:
                # 其他游戏使用默认屏幕尺寸
                self.current_game = game_class(self.screen, self.clock)
            self.state = 'game'
        except Exception as e:
            try:
                print(f"启动游戏 {game_name} 时出错: {e}")
            except UnicodeEncodeError:
                error_msg = str(e).encode('utf-8', errors='ignore').decode('utf-8')
                print(f"启动游戏 {game_name.encode('utf-8', errors='ignore').decode('utf-8')} 时出错: {error_msg}")
    
    def _draw_menu(self):
        """绘制菜单界面"""
        self.screen.fill(COLOR_BACKGROUND)
        
        # 绘制标题
        title_text = self.font_title.render("游戏中心", True, COLOR_TITLE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # 绘制游戏列表
        if not self.games:
            # 没有游戏时显示提示
            no_game_text = self.font_info.render(
                "暂无可用游戏，请在 games 目录下添加游戏模块", 
                True, COLOR_TEXT
            )
            no_game_rect = no_game_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(no_game_text, no_game_rect)
        else:
            # 绘制游戏按钮
            button_height = 60
            button_spacing = 20
            start_y = 200
            mouse_pos = pygame.mouse.get_pos()
            
            for i, (game_name, _) in enumerate(self.games.items()):
                button_y = start_y + i * (button_height + button_spacing)
                button_rect = pygame.Rect(200, button_y, 400, button_height)
                
                # 判断鼠标悬停
                is_hover = button_rect.collidepoint(mouse_pos)
                button_color = COLOR_BUTTON_HOVER if is_hover else COLOR_BUTTON
                
                # 绘制按钮
                pygame.draw.rect(self.screen, button_color, button_rect, border_radius=10)
                pygame.draw.rect(self.screen, COLOR_TEXT, button_rect, 2, border_radius=10)
                
                # 绘制按钮文字
                button_text = self.font_button.render(game_name, True, COLOR_BUTTON_TEXT)
                text_rect = button_text.get_rect(center=button_rect.center)
                self.screen.blit(button_text, text_rect)
        
        # 绘制提示信息
        hint_text = self.font_info.render("点击游戏按钮开始游戏，按 ESC 返回菜单", True, COLOR_TEXT)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        self.screen.blit(hint_text, hint_rect)


class BaseGame:
    """游戏基类，所有游戏都应继承此类"""
    
    GAME_NAME = "未命名游戏"  # 子类应重写此属性
    
    def __init__(self, screen: pygame.Surface, clock: pygame.time.Clock):
        """
        初始化游戏
        
        Args:
            screen: Pygame 屏幕表面
            clock: Pygame 时钟对象
        """
        self.screen = screen
        self.clock = clock
        self.running = True
    
    def run(self) -> Optional[str]:
        """
        运行游戏主循环
        
        Returns:
            'quit': 用户退出游戏
            None: 游戏正常结束
        """
        raise NotImplementedError("子类必须实现 run() 方法")
    
    def handle_events(self):
        """处理游戏事件，子类可重写"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 'quit'
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return 'quit'
        return None
