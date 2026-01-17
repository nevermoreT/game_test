"""
测试贪吃蛇游戏模块
"""
import pytest
import pygame
from games.snake import Snake
from unittest.mock import Mock, patch


class TestSnake:
    """测试贪吃蛇游戏类"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_snake_init(self):
        """测试Snake初始化"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = Snake(mock_screen, mock_clock)
            assert game.snake is not None
            assert len(game.snake) > 0
            assert game.score == 0
            assert game.game_over is False
            assert game.paused is False
    
    def test_snake_game_name(self):
        """测试游戏名称"""
        assert Snake.GAME_NAME == "贪吃蛇"
    
    def test_snake_generate_food(self):
        """测试食物生成"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = Snake(mock_screen, mock_clock)
            food = game._generate_food()
            assert food is not None
            assert isinstance(food, tuple)
            assert len(food) == 2
            # 食物不应该在蛇身上
            assert food not in game.snake


if __name__ == "__main__":
    pytest.main([__file__])
