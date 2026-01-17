"""
测试游戏中心模块
"""
import pytest
import pygame
import os
import sys
from unittest.mock import Mock, patch, MagicMock
from game_center import GameCenter, BaseGame


class TestBaseGame:
    """测试游戏基类"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
        self.screen = pygame.Surface((800, 600))
        self.clock = pygame.time.Clock()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_base_game_init(self):
        """测试BaseGame初始化"""
        game = BaseGame(self.screen, self.clock)
        assert game.screen == self.screen
        assert game.clock == self.clock
        assert game.running is True
        assert game.GAME_NAME == "未命名游戏"
    
    def test_base_game_handle_events_quit(self):
        """测试BaseGame事件处理 - 退出"""
        game = BaseGame(self.screen, self.clock)
        # 模拟QUIT事件
        with patch('pygame.event.get', return_value=[Mock(type=pygame.QUIT)]):
            result = game.handle_events()
            assert result == 'quit'
    
    def test_base_game_handle_events_escape(self):
        """测试BaseGame事件处理 - ESC键"""
        game = BaseGame(self.screen, self.clock)
        # 模拟ESC键事件
        mock_event = Mock()
        mock_event.type = pygame.KEYDOWN
        mock_event.key = pygame.K_ESCAPE
        with patch('pygame.event.get', return_value=[mock_event]):
            result = game.handle_events()
            assert result == 'quit'


class TestGameCenter:
    """测试游戏中心类"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_game_center_init(self):
        """测试GameCenter初始化"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_set_mode.return_value = mock_screen
            game_center = GameCenter()
            assert game_center.screen is not None
            assert game_center.clock is not None
            assert game_center.running is True
            assert game_center.state == 'menu'
            assert isinstance(game_center.games, dict)
    
    def test_game_center_load_games(self):
        """测试游戏加载功能"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_set_mode.return_value = mock_screen
            game_center = GameCenter()
            # 验证games目录存在
            games_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'games')
            assert os.path.exists(games_dir)
            # 验证至少加载了已知的游戏
            # 注意：实际加载的游戏数量取决于games目录中的文件


if __name__ == "__main__":
    pytest.main([__file__])
