"""
测试坦克大战游戏模块
"""
import pytest
import pygame
import math
from unittest.mock import Mock, patch
from games.tank_battle import (
    TankBattle, Tank, Bullet,
    SCREEN_WIDTH, SCREEN_HEIGHT
)


class TestBullet:
    """测试子弹类"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_bullet_init(self):
        """测试子弹初始化"""
        bullet = Bullet(100, 100, 0, True, 0.0)
        assert bullet.x == 100
        assert bullet.y == 100
        assert bullet.angle == 0
        assert bullet.is_player is True
        assert bullet.power_charge == 0.0
        assert bullet.active is True
        assert bullet.damage == 1  # 无蓄力时伤害为1
    
    def test_bullet_charge_damage(self):
        """测试蓄力伤害计算"""
        # 无蓄力
        bullet1 = Bullet(100, 100, 0, True, 0.0)
        assert bullet1.damage == 1
        
        # 50%蓄力
        bullet2 = Bullet(100, 100, 0, True, 0.5)
        assert bullet2.damage == 2
        
        # 100%蓄力
        bullet3 = Bullet(100, 100, 0, True, 1.0)
        assert bullet3.damage == 3
    
    def test_bullet_charge_speed(self):
        """测试蓄力速度加成"""
        bullet1 = Bullet(100, 100, 0, True, 0.0)
        base_speed = bullet1.speed
        
        bullet2 = Bullet(100, 100, 0, True, 1.0)
        assert bullet2.speed > base_speed
        # 100%蓄力应该增加150%速度
        expected_speed = base_speed * 2.5
        assert abs(bullet2.speed - expected_speed) < 0.1
    
    def test_bullet_update(self):
        """测试子弹更新"""
        bullet = Bullet(100, 100, 0, True, 0.0)
        initial_x = bullet.x
        bullet.update()
        assert bullet.x > initial_x  # 向右移动
    
    def test_bullet_get_rect(self):
        """测试子弹碰撞矩形"""
        bullet = Bullet(100, 100, 0, True, 0.0)
        rect = bullet.get_rect()
        assert rect.width == bullet.size * 2
        assert rect.height == bullet.size * 2


class TestTank:
    """测试坦克类"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_tank_init(self):
        """测试坦克初始化"""
        tank = Tank(100, 100, 0, True)
        assert tank.x == 100
        assert tank.y == 100
        assert tank.angle == 0
        assert tank.is_player is True
        assert tank.health == 3
        assert tank.max_health == 3
        assert tank.charging is False
        assert tank.charge_time == 0
    
    def test_tank_take_damage(self):
        """测试坦克受到伤害"""
        tank = Tank(100, 100, 0, True)
        initial_health = tank.health
        
        # 基础伤害
        result = tank.take_damage(1)
        assert tank.health == initial_health - 1
        assert result is False  # 未死亡
        
        # 高伤害
        tank.health = 3
        result = tank.take_damage(3)
        assert tank.health == 0
        assert result is True  # 死亡
    
    def test_tank_charging(self):
        """测试坦克蓄力功能"""
        tank = Tank(100, 100, 0, True)
        
        # 开始蓄力
        tank.start_charging()
        assert tank.charging is True
        assert tank.charge_time == 0
        
        # 更新蓄力
        tank.update_charging()
        assert tank.charge_time == 1
        
        # 停止蓄力
        charge_value = tank.stop_charging()
        assert tank.charging is False
        assert charge_value > 0
        assert charge_value <= 1.0
    
    def test_tank_shoot(self):
        """测试坦克射击"""
        tank = Tank(100, 100, 0, True)
        tank.shoot_cooldown = 0  # 重置冷却
        
        bullet = tank.shoot(0.5)  # 50%蓄力
        assert bullet is not None
        assert bullet.is_player is True
        assert bullet.power_charge == 0.5
        assert bullet.damage == 2
        assert tank.shoot_cooldown > 0
    
    def test_tank_shoot_cooldown(self):
        """测试射击冷却"""
        tank = Tank(100, 100, 0, True)
        tank.shoot_cooldown = 10
        
        bullet = tank.shoot()
        assert bullet is None  # 冷却中无法射击
    
    def test_tank_get_rect(self):
        """测试坦克碰撞矩形"""
        tank = Tank(100, 100, 0, True)
        rect = tank.get_rect()
        assert rect.width == tank.size * 2
        assert rect.height == tank.size * 2


class TestTankBattle:
    """测试坦克大战游戏类"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_tank_battle_init(self):
        """测试TankBattle初始化"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = TankBattle(mock_screen, mock_clock)
            assert game.player is not None
            assert game.player.is_player is True
            assert game.game_over is False
            assert game.score == 0
            assert game.wave == 1
            assert len(game.enemies) > 0
            assert len(game.walls) > 0
    
    def test_tank_battle_game_name(self):
        """测试游戏名称"""
        assert TankBattle.GAME_NAME == "坦克大战"


if __name__ == "__main__":
    pytest.main([__file__])
