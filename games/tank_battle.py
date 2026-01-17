"""
坦克大战游戏 (Tank Battle)
"""
import pygame
import random
import math
from typing import Optional, List, Tuple
from game_center import BaseGame
from font_utils import get_chinese_font

# 游戏配置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
TANK_SIZE = 30
BULLET_SIZE = 6
WALL_SIZE = 20
TANK_SPEED = 3
BULLET_SPEED = 8
ENEMY_SPEED = 2

# 颜色定义
COLOR_BACKGROUND = (50, 50, 50)
COLOR_PLAYER_TANK = (255, 255, 0)  # 黄色（FC风格）
COLOR_PLAYER_TANK_DARK = (200, 200, 0)  # 深黄色
COLOR_ENEMY_TANK = (255, 0, 0)  # 红色（FC风格）
COLOR_ENEMY_TANK_DARK = (180, 0, 0)  # 深红色
COLOR_TANK_OUTLINE = (0, 0, 0)  # 黑色边框
COLOR_BULLET = (255, 255, 255)  # 白色子弹
COLOR_WALL = (100, 100, 100)
COLOR_TEXT = (255, 255, 255)
COLOR_GRASS = (34, 139, 34)


class Bullet:
    """子弹类"""
    
    def __init__(self, x: float, y: float, angle: float, is_player: bool, power_charge: float = 0.0):
        """
        初始化子弹
        
        Args:
            x, y: 子弹起始位置
            angle: 发射角度（弧度）
            is_player: 是否为玩家子弹
            power_charge: 蓄力值（0.0-1.0），影响子弹大小和速度
        """
        self.x = x
        self.y = y
        self.angle = angle
        self.is_player = is_player
        self.power_charge = power_charge  # 蓄力值 0.0-1.0
        # 蓄力影响：速度增加，大小增加，伤害增加
        self.speed = BULLET_SPEED * (1.0 + power_charge * 1.5)  # 基础速度 + 最多150%加成
        self.size = int(BULLET_SIZE * (1.0 + power_charge * 1.0))  # 基础大小 + 最多100%加成
        # 基础伤害为1，蓄力后最多造成3点伤害
        self.damage = 1 + int(power_charge * 2)  # 伤害：1-3点
        self.active = True
    
    def update(self):
        """更新子弹位置"""
        if not self.active:
            return
        
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed
        
        # 检查是否超出屏幕
        if (self.x < 0 or self.x > SCREEN_WIDTH or 
            self.y < 0 or self.y > SCREEN_HEIGHT):
            self.active = False
    
    def draw(self, screen: pygame.Surface):
        """绘制子弹（FC风格，支持蓄力效果）"""
        if not self.active:
            return
        
        # 根据蓄力值改变颜色（蓄力越高越亮）
        if self.power_charge > 0:
            # 蓄力子弹：从白色渐变到黄色
            intensity = int(255 * (1.0 - self.power_charge * 0.3))
            bullet_color = (255, intensity, intensity)
        else:
            bullet_color = COLOR_BULLET
        
        # FC风格的子弹：方块（蓄力后更大）
        bullet_rect = pygame.Rect(
            int(self.x - self.size),
            int(self.y - self.size),
            self.size * 2,
            self.size * 2
        )
        pygame.draw.rect(screen, bullet_color, bullet_rect)
        pygame.draw.rect(screen, COLOR_TANK_OUTLINE, bullet_rect, 1)
    
    def get_rect(self) -> pygame.Rect:
        """获取子弹碰撞矩形"""
        return pygame.Rect(int(self.x - self.size), int(self.y - self.size), 
                          self.size * 2, self.size * 2)


class Tank:
    """坦克类"""
    
    def __init__(self, x: float, y: float, angle: float, is_player: bool):
        """
        初始化坦克
        
        Args:
            x, y: 坦克位置
            angle: 坦克朝向角度（弧度）
            is_player: 是否为玩家坦克
        """
        self.x = x
        self.y = y
        self.angle = angle
        self.is_player = is_player
        self.size = TANK_SIZE
        self.speed = TANK_SPEED if is_player else ENEMY_SPEED
        self.health = 3
        self.max_health = 3
        self.shoot_cooldown = 0
        self.shoot_interval = 30 if is_player else 60  # 射击冷却时间
        # 蓄力攻击相关
        self.charging = False  # 是否正在蓄力
        self.charge_time = 0  # 蓄力时间（帧数）
        self.max_charge_time = 60  # 最大蓄力时间（1秒，60帧）
    
    def update(self, walls: List[pygame.Rect]):
        """更新坦克状态"""
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
    
    def move(self, dx: float, dy: float, walls: List[pygame.Rect]):
        """移动坦克（带碰撞检测）"""
        new_x = self.x + dx
        new_y = self.y + dy
        
        # 边界检测
        if new_x < self.size or new_x > SCREEN_WIDTH - self.size:
            return
        if new_y < self.size or new_y > SCREEN_HEIGHT - self.size:
            return
        
        # 墙壁碰撞检测
        tank_rect = pygame.Rect(int(new_x - self.size), int(new_y - self.size),
                               self.size * 2, self.size * 2)
        for wall in walls:
            if tank_rect.colliderect(wall):
                return
        
        self.x = new_x
        self.y = new_y
    
    def shoot(self, power_charge: float = 0.0) -> Optional[Bullet]:
        """
        发射子弹
        
        Args:
            power_charge: 蓄力值（0.0-1.0），仅玩家使用
        
        Returns:
            Bullet对象或None
        """
        if self.shoot_cooldown > 0:
            return None
        
        self.shoot_cooldown = self.shoot_interval
        bullet_x = self.x + math.cos(self.angle) * (self.size + 5)
        bullet_y = self.y + math.sin(self.angle) * (self.size + 5)
        return Bullet(bullet_x, bullet_y, self.angle, self.is_player, power_charge)
    
    def start_charging(self):
        """开始蓄力（仅玩家）"""
        if self.is_player:
            self.charging = True
            self.charge_time = 0
    
    def update_charging(self):
        """更新蓄力状态"""
        if self.charging and self.is_player:
            self.charge_time += 1
            if self.charge_time >= self.max_charge_time:
                self.charge_time = self.max_charge_time
    
    def stop_charging(self) -> float:
        """
        停止蓄力并返回蓄力值
        
        Returns:
            蓄力值（0.0-1.0）
        """
        if not self.charging:
            return 0.0
        
        self.charging = False
        charge_value = min(self.charge_time / self.max_charge_time, 1.0)
        self.charge_time = 0
        return charge_value
    
    def draw(self, screen: pygame.Surface):
        """绘制坦克（FC风格）"""
        # 确定方向（上下左右四个方向）
        angle_deg = math.degrees(self.angle) % 360
        if angle_deg < 45 or angle_deg >= 315:
            direction = 'right'  # 右
        elif angle_deg < 135:
            direction = 'down'  # 下
        elif angle_deg < 225:
            direction = 'left'  # 左
        else:
            direction = 'up'  # 上
        
        # 颜色选择
        main_color = COLOR_PLAYER_TANK if self.is_player else COLOR_ENEMY_TANK
        dark_color = COLOR_PLAYER_TANK_DARK if self.is_player else COLOR_ENEMY_TANK_DARK
        
        # 坦克主体（方形，FC风格）
        tank_size = self.size
        tank_rect = pygame.Rect(
            int(self.x - tank_size), 
            int(self.y - tank_size),
            tank_size * 2, 
            tank_size * 2
        )
        
        # 绘制坦克主体（带边框）
        pygame.draw.rect(screen, main_color, tank_rect)
        pygame.draw.rect(screen, COLOR_TANK_OUTLINE, tank_rect, 2)
        
        # 绘制坦克内部装饰（FC风格的双线）
        inner_margin = 4
        inner_rect = pygame.Rect(
            int(self.x - tank_size + inner_margin),
            int(self.y - tank_size + inner_margin),
            (tank_size - inner_margin) * 2,
            (tank_size - inner_margin) * 2
        )
        pygame.draw.rect(screen, dark_color, inner_rect)
        pygame.draw.rect(screen, COLOR_TANK_OUTLINE, inner_rect, 1)
        
        # 绘制炮管（根据方向）
        barrel_length = tank_size + 8
        barrel_width = 6
        
        if direction == 'up':
            # 向上
            barrel_rect = pygame.Rect(
                int(self.x - barrel_width // 2),
                int(self.y - tank_size - barrel_length),
                barrel_width,
                barrel_length
            )
        elif direction == 'down':
            # 向下
            barrel_rect = pygame.Rect(
                int(self.x - barrel_width // 2),
                int(self.y + tank_size),
                barrel_width,
                barrel_length
            )
        elif direction == 'left':
            # 向左
            barrel_rect = pygame.Rect(
                int(self.x - tank_size - barrel_length),
                int(self.y - barrel_width // 2),
                barrel_length,
                barrel_width
            )
        else:  # right
            # 向右
            barrel_rect = pygame.Rect(
                int(self.x + tank_size),
                int(self.y - barrel_width // 2),
                barrel_length,
                barrel_width
            )
        
        pygame.draw.rect(screen, main_color, barrel_rect)
        pygame.draw.rect(screen, COLOR_TANK_OUTLINE, barrel_rect, 1)
        
        # 绘制坦克中心的装饰点（FC风格）
        center_size = 3
        center_rect = pygame.Rect(
            int(self.x - center_size),
            int(self.y - center_size),
            center_size * 2,
            center_size * 2
        )
        pygame.draw.rect(screen, COLOR_TANK_OUTLINE, center_rect)
        
        # 生命值条
        if self.health < self.max_health:
            bar_width = self.size * 2
            bar_height = 4
            bar_x = self.x - bar_width // 2
            bar_y = self.y - self.size - 10
            
            # 背景
            pygame.draw.rect(screen, (100, 0, 0), 
                           (bar_x, bar_y, bar_width, bar_height))
            # 生命值
            health_width = int(bar_width * (self.health / self.max_health))
            pygame.draw.rect(screen, (0, 255, 0), 
                           (bar_x, bar_y, health_width, bar_height))
    
    def get_rect(self) -> pygame.Rect:
        """获取坦克碰撞矩形"""
        return pygame.Rect(int(self.x - self.size), int(self.y - self.size),
                          self.size * 2, self.size * 2)
    
    def take_damage(self, damage: int = 1):
        """
        受到伤害
        
        Args:
            damage: 伤害值，默认为1
        
        Returns:
            是否被摧毁
        """
        self.health -= damage
        return self.health <= 0


class TankBattle(BaseGame):
    """坦克大战游戏类"""
    
    GAME_NAME = "坦克大战"
    
    def __init__(self, screen: pygame.Surface, clock: pygame.time.Clock):
        """初始化坦克大战游戏"""
        super().__init__(screen, clock)
        
        # 游戏状态
        self.game_over = False
        self.paused = False
        self.score = 0
        self.wave = 1
        self.enemies_killed = 0
        
        # 按键状态跟踪（避免重复触发）
        self.keys_pressed = {
            pygame.K_p: False,
            pygame.K_r: False,
        }
        
        # 创建玩家坦克
        self.player = Tank(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100, -math.pi / 2, True)
        
        # 敌方坦克列表
        self.enemies: List[Tank] = []
        
        # 子弹列表
        self.bullets: List[Bullet] = []
        
        # 创建墙壁/障碍物
        self.walls = self._create_walls()
        
        # 生成初始敌人
        self._spawn_enemies(3)
        
        # 字体
        self.font_title = get_chinese_font(48)
        self.font_info = get_chinese_font(24)
        self.font_score = get_chinese_font(20)
    
    def _create_walls(self) -> List[pygame.Rect]:
        """创建墙壁/障碍物"""
        walls = []
        
        # 创建一些随机墙壁
        wall_positions = [
            # 左侧墙壁
            (100, 150, 3, 8),
            (150, 300, 3, 6),
            # 右侧墙壁
            (SCREEN_WIDTH - 100, 200, 3, 8),
            (SCREEN_WIDTH - 150, 400, 3, 6),
            # 中间障碍
            (SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT // 2 - 50, 4, 4),
            # 底部障碍
            (200, SCREEN_HEIGHT - 150, 5, 3),
            (SCREEN_WIDTH - 250, SCREEN_HEIGHT - 150, 5, 3),
        ]
        
        for x, y, w, h in wall_positions:
            for i in range(w):
                for j in range(h):
                    wall_x = x + i * WALL_SIZE
                    wall_y = y + j * WALL_SIZE
                    walls.append(pygame.Rect(wall_x, wall_y, WALL_SIZE, WALL_SIZE))
        
        return walls
    
    def _spawn_enemies(self, count: int):
        """生成敌人"""
        spawn_positions = [
            (100, 100),
            (SCREEN_WIDTH - 100, 100),
            (SCREEN_WIDTH // 2, 100),
            (200, 150),
            (SCREEN_WIDTH - 200, 150),
        ]
        
        for i in range(count):
            if i < len(spawn_positions):
                x, y = spawn_positions[i]
            else:
                x = random.randint(50, SCREEN_WIDTH - 50)
                y = random.randint(50, 200)
            
            angle = random.uniform(0, 2 * math.pi)
            enemy = Tank(x, y, angle, False)
            self.enemies.append(enemy)
    
    def _handle_input(self):
        """处理玩家输入（禁止斜向移动）"""
        if self.game_over:
            return
        
        # 如果暂停，只允许按P继续
        if self.paused:
            return
        
        keys = pygame.key.get_pressed()
        
        # 移动控制（只允许单一方向，禁止斜向移动）
        move_x, move_y = 0, 0
        
        # 优先检查垂直方向（上下）
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            move_y = -self.player.speed
            self.player.angle = -math.pi / 2
        elif keys[pygame.K_s] or keys[pygame.K_DOWN]:
            move_y = self.player.speed
            self.player.angle = math.pi / 2
        # 如果没有垂直方向输入，再检查水平方向（左右）
        elif keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move_x = -self.player.speed
            self.player.angle = math.pi
        elif keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move_x = self.player.speed
            self.player.angle = 0
        
        # 执行移动（只允许单一方向）
        if move_x != 0 or move_y != 0:
            self.player.move(move_x, move_y, self.walls)
        
        # 蓄力攻击控制
        if keys[pygame.K_SPACE]:
            # 按住空格开始/继续蓄力
            if not self.player.charging:
                self.player.start_charging()
            self.player.update_charging()
        else:
            # 松开空格发射蓄力子弹
            if self.player.charging:
                charge_value = self.player.stop_charging()
                bullet = self.player.shoot(charge_value)
                if bullet:
                    self.bullets.append(bullet)
    
    def _update_enemies(self):
        """更新敌人AI（禁止斜向移动）"""
        for enemy in self.enemies:
            if not enemy:
                continue
            
            enemy.update(self.walls)
            
            # 简单的AI：随机改变方向（只允许四个方向）
            if random.random() < 0.02:  # 2% 概率改变方向
                # 只允许四个方向：上、下、左、右
                directions = [
                    -math.pi / 2,  # 上
                    math.pi / 2,   # 下
                    math.pi,       # 左
                    0              # 右
                ]
                enemy.angle = random.choice(directions)
            
            # 移动（只允许单一方向，禁止斜向）
            # 根据角度确定移动方向
            dx, dy = 0, 0
            angle_deg = math.degrees(enemy.angle) % 360
            if abs(angle_deg - 270) < 45 or abs(angle_deg - (-90)) < 45:  # 上
                dy = -enemy.speed
            elif abs(angle_deg - 90) < 45:  # 下
                dy = enemy.speed
            elif abs(angle_deg - 180) < 45:  # 左
                dx = -enemy.speed
            else:  # 右
                dx = enemy.speed
            
            if dx != 0 or dy != 0:
                enemy.move(dx, dy, self.walls)
            
            # 随机射击
            if random.random() < 0.01:  # 1% 概率射击
                bullet = enemy.shoot()
                if bullet:
                    self.bullets.append(bullet)
    
    def _check_collisions(self):
        """检查碰撞"""
        # 子弹与墙壁碰撞
        for bullet in self.bullets[:]:
            if not bullet.active:
                continue
            
            bullet_rect = bullet.get_rect()
            for wall in self.walls:
                if bullet_rect.colliderect(wall):
                    bullet.active = False
                    break
        
        # 玩家子弹与敌人碰撞
        for bullet in self.bullets[:]:
            if not bullet.active or not bullet.is_player:
                continue
            
            bullet_rect = bullet.get_rect()
            for enemy in self.enemies[:]:
                if bullet_rect.colliderect(enemy.get_rect()):
                    bullet.active = False
                    # 使用子弹的伤害值
                    if enemy.take_damage(bullet.damage):
                        self.enemies.remove(enemy)
                        # 蓄力击杀获得额外分数
                        bonus_score = int(bullet.power_charge * 50)  # 最多额外50分
                        self.score += 100 + bonus_score
                        self.enemies_killed += 1
                    break
        
        # 敌人子弹与玩家碰撞
        for bullet in self.bullets[:]:
            if not bullet.active or bullet.is_player:
                continue
            
            bullet_rect = bullet.get_rect()
            if bullet_rect.colliderect(self.player.get_rect()):
                bullet.active = False
                # 使用子弹的伤害值（敌人子弹基础伤害为1）
                if self.player.take_damage(bullet.damage):
                    self.game_over = True
        
        # 更新子弹
        for bullet in self.bullets[:]:
            bullet.update()
            if not bullet.active:
                self.bullets.remove(bullet)
    
    def _spawn_new_wave(self):
        """生成新一波敌人"""
        if len(self.enemies) == 0:
            self.wave += 1
            self._spawn_enemies(3 + self.wave)
    
    def _update(self):
        """更新游戏状态"""
        if self.game_over or self.paused:
            return
        
        self.player.update(self.walls)
        # 更新玩家蓄力状态（如果正在蓄力）
        if self.player.charging:
            self.player.update_charging()
        self._update_enemies()
        self._check_collisions()
        self._spawn_new_wave()
    
    def _draw(self):
        """绘制游戏画面"""
        self.screen.fill(COLOR_BACKGROUND)
        
        # 绘制草地背景（网格）
        for x in range(0, SCREEN_WIDTH, 40):
            for y in range(0, SCREEN_HEIGHT, 40):
                if (x // 40 + y // 40) % 2 == 0:
                    pygame.draw.rect(self.screen, COLOR_GRASS, 
                                   (x, y, 40, 40))
        
        # 绘制墙壁
        for wall in self.walls:
            pygame.draw.rect(self.screen, COLOR_WALL, wall)
            pygame.draw.rect(self.screen, (0, 0, 0), wall, 2)
        
        # 绘制子弹
        for bullet in self.bullets:
            bullet.draw(self.screen)
        
        # 绘制敌人
        for enemy in self.enemies:
            enemy.draw(self.screen)
        
        # 绘制玩家
        self.player.draw(self.screen)
        
        # 绘制UI信息
        score_text = self.font_score.render(f"分数: {self.score}", True, COLOR_TEXT)
        self.screen.blit(score_text, (10, 10))
        
        wave_text = self.font_score.render(f"波次: {self.wave}", True, COLOR_TEXT)
        self.screen.blit(wave_text, (10, 35))
        
        enemies_text = self.font_score.render(f"敌人: {len(self.enemies)}", True, COLOR_TEXT)
        self.screen.blit(enemies_text, (10, 60))
        
        health_text = self.font_score.render(f"生命: {self.player.health}", True, COLOR_TEXT)
        self.screen.blit(health_text, (10, 85))
        
        # 绘制蓄力指示器
        if self.player.charging:
            charge_percent = min(self.player.charge_time / self.player.max_charge_time, 1.0)
            charge_width = 200
            charge_height = 8
            charge_x = 10
            charge_y = 110
            
            # 背景
            pygame.draw.rect(self.screen, (50, 50, 50), 
                           (charge_x, charge_y, charge_width, charge_height))
            # 蓄力条（从蓝色到红色）
            charge_fill_width = int(charge_width * charge_percent)
            if charge_percent < 0.5:
                # 蓝色到黄色
                charge_color = (
                    int(0 + (255 * charge_percent * 2)),
                    int(0 + (255 * charge_percent * 2)),
                    255
                )
            else:
                # 黄色到红色
                charge_color = (
                    255,
                    int(255 - (255 * (charge_percent - 0.5) * 2)),
                    0
                )
            pygame.draw.rect(self.screen, charge_color, 
                           (charge_x, charge_y, charge_fill_width, charge_height))
            pygame.draw.rect(self.screen, COLOR_TEXT, 
                           (charge_x, charge_y, charge_width, charge_height), 1)
            
            # 蓄力文字和伤害提示
            charge_text = self.font_score.render(f"蓄力: {int(charge_percent * 100)}%", True, COLOR_TEXT)
            self.screen.blit(charge_text, (charge_x + charge_width + 10, charge_y - 2))
            
            # 显示预计伤害
            expected_damage = 1 + int(charge_percent * 2)
            damage_text = self.font_score.render(f"伤害: {expected_damage}", True, (255, 200, 0))
            self.screen.blit(damage_text, (charge_x + charge_width + 10, charge_y + 15))
        
        # 绘制暂停提示
        if self.paused:
            # 半透明遮罩
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            # 暂停标题
            pause_title = self.font_title.render("游戏已暂停", True, COLOR_TEXT)
            pause_title_rect = pause_title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
            self.screen.blit(pause_title, pause_title_rect)
            
            # 继续提示
            pause_text = self.font_info.render("按 P 键继续游戏", True, COLOR_TEXT)
            pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
            self.screen.blit(pause_text, pause_rect)
            
            # 返回菜单提示
            menu_hint = self.font_info.render("按 ESC 键返回游戏中心", True, COLOR_TEXT)
            menu_hint_rect = menu_hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 40))
            self.screen.blit(menu_hint, menu_hint_rect)
        
        # 绘制游戏结束界面
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            game_over_text = self.font_title.render("游戏结束!", True, COLOR_TEXT)
            game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60))
            self.screen.blit(game_over_text, game_over_rect)
            
            final_score_text = self.font_info.render(f"最终分数: {self.score}", True, COLOR_TEXT)
            final_score_rect = final_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
            self.screen.blit(final_score_text, final_score_rect)
            
            wave_final_text = self.font_info.render(f"到达波次: {self.wave}", True, COLOR_TEXT)
            wave_final_rect = wave_final_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
            self.screen.blit(wave_final_text, wave_final_rect)
            
            hint_text = self.font_info.render("按 ESC 返回菜单，按 R 重新开始", True, COLOR_TEXT)
            hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            self.screen.blit(hint_text, hint_rect)
    
    def handle_events(self):
        """处理游戏事件（重写基类方法以支持暂停）"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 'quit'
            elif event.type == pygame.KEYDOWN:
                # ESC 键返回菜单
                if event.key == pygame.K_ESCAPE:
                    return 'quit'
                # P 键切换暂停状态（游戏未结束时）
                elif event.key == pygame.K_p:
                    # 只在按键刚按下时触发，避免重复
                    if not self.keys_pressed[pygame.K_p] and not self.game_over:
                        self.paused = not self.paused
                        self.keys_pressed[pygame.K_p] = True
                # R 键重新开始（仅在游戏结束时）
                elif event.key == pygame.K_r:
                    # 只在按键刚按下时触发，避免重复
                    if not self.keys_pressed[pygame.K_r] and self.game_over:
                        self.keys_pressed[pygame.K_r] = True
                        # 重新初始化游戏
                        self.__init__(self.screen, self.clock)
                        # 重新初始化后，继续游戏循环
                        return 'restart'
                    elif not self.game_over:
                        # 游戏未结束时，也标记按键状态（避免后续误触发）
                        self.keys_pressed[pygame.K_r] = True
            elif event.type == pygame.KEYUP:
                # 按键释放时重置状态
                if event.key == pygame.K_p:
                    self.keys_pressed[pygame.K_p] = False
                elif event.key == pygame.K_r:
                    self.keys_pressed[pygame.K_r] = False
        return None
    
    def run(self) -> Optional[str]:
        """运行游戏主循环"""
        while self.running:
            # 处理事件（必须在每帧开始时处理，确保事件不被遗漏）
            result = self.handle_events()
            if result == 'quit':
                return 'quit'
            elif result == 'restart':
                # 重新初始化后，继续游戏循环
                continue
            
            self._handle_input()
            
            # 只有在未暂停且未结束时才更新游戏状态
            if not self.paused:
                self._update()
            
            self._draw()
            
            pygame.display.flip()
            self.clock.tick(60)  # 60 FPS
        
        return None
