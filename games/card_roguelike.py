"""
卡牌Roguelike游戏 (Card Roguelike)
基于设计文档实现的卡牌策略Roguelike游戏
"""
import pygame
import random
import math
from typing import Optional, List, Dict, Tuple
from enum import Enum
from game_center import BaseGame
from font_utils import get_chinese_font

# 游戏配置
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
CARD_WIDTH = 120
CARD_HEIGHT = 160
HAND_Y = SCREEN_HEIGHT - CARD_HEIGHT - 20

# 颜色定义
COLOR_BACKGROUND = (20, 20, 30)
COLOR_TEXT = (255, 255, 255)
COLOR_CARD_BG = (40, 40, 60)
COLOR_CARD_ATTACK = (200, 50, 50)
COLOR_CARD_SKILL = (50, 150, 200)
COLOR_CARD_POWER = (150, 50, 200)
COLOR_CARD_CURSE = (100, 100, 100)
COLOR_ENEMY = (200, 100, 100)
COLOR_PLAYER = (100, 150, 200)
COLOR_HP = (255, 50, 50)
COLOR_ENERGY = (255, 200, 50)
COLOR_ARMOR = (150, 200, 255)


class CardType(Enum):
    """卡牌类型"""
    ATTACK = "攻击"
    SKILL = "技能"
    POWER = "能力"
    CURSE = "诅咒"


class Card:
    """卡牌类"""
    
    def __init__(self, name: str, card_type: CardType, cost: int, description: str, 
                 effect_func=None, upgraded: bool = False):
        """
        初始化卡牌
        
        Args:
            name: 卡牌名称
            card_type: 卡牌类型
            cost: 能量消耗
            description: 卡牌描述
            effect_func: 效果函数
            upgraded: 是否已升级
        """
        self.name = name
        self.type = card_type
        self.cost = cost
        self.base_cost = cost
        self.description = description
        self.effect_func = effect_func
        self.upgraded = upgraded
        self.exhaust = False  # 是否消耗（使用后移除）
    
    def play(self, player, enemy):
        """使用卡牌"""
        if self.effect_func:
            return self.effect_func(player, enemy, self)
        return False
    
    def upgrade(self):
        """升级卡牌"""
        self.upgraded = True
        # 升级效果在具体卡牌中实现


class Player:
    """玩家角色类"""
    
    def __init__(self, class_name: str = "战士"):
        """初始化玩家"""
        self.class_name = class_name
        self.max_hp = 80 if class_name == "战士" else (70 if class_name == "盗贼" else 60)
        self.hp = self.max_hp
        self.max_energy = 3
        self.energy = self.max_energy
        self.armor = 0
        self.strength = 0  # 力量（增加攻击伤害）
        self.dexterity = 0  # 敏捷（增加护甲）
        self.block_retain = False  # 护甲保留（壁垒效果）
        
        # 卡组
        self.deck: List[Card] = []
        self.hand: List[Card] = []
        self.discard_pile: List[Card] = []
        self.exhaust_pile: List[Card] = []
        
        # 遗物
        self.relics: List[str] = []
        
        # 药水
        self.potions: List[str] = []
        self.max_potions = 3  # 最大药水数量
        
        # 初始化卡组
        self._init_deck()
    
    def _init_deck(self):
        """初始化卡组"""
        # 基础卡组（根据职业不同）
        if self.class_name == "战士":
            for _ in range(4):
                self.deck.append(self._create_strike())
            for _ in range(4):
                self.deck.append(self._create_defend())
            self.deck.append(self._create_bash())
        elif self.class_name == "盗贼":
            for _ in range(5):
                self.deck.append(self._create_strike())
            for _ in range(5):
                self.deck.append(self._create_defend())
            self.deck.append(self._create_poison_stab())
        else:  # 法师
            for _ in range(4):
                self.deck.append(self._create_strike())
            for _ in range(3):
                self.deck.append(self._create_defend())
            self.deck.append(self._create_fireball())
        
        random.shuffle(self.deck)
    
    def _create_strike(self):
        """创建打击卡"""
        def effect(player, enemy, card):
            damage = 6 if not card.upgraded else 9
            damage += player.strength
            enemy.take_damage(damage)
            return True
        return Card("打击", CardType.ATTACK, 1, "造成6伤害", effect)
    
    def _create_defend(self):
        """创建防御卡"""
        def effect(player, enemy, card):
            armor = 5 if not card.upgraded else 8
            armor += player.dexterity
            player.gain_armor(armor)
            return True
        return Card("防御", CardType.SKILL, 1, "获得5护甲", effect)
    
    def _create_bash(self):
        """创建重击卡（战士）"""
        def effect(player, enemy, card):
            damage = 15 if not card.upgraded else 20
            damage += player.strength
            enemy.take_damage(damage)
            enemy.vulnerable = 2  # 易伤2回合
            return True
        return Card("重击", CardType.ATTACK, 2, "造成15伤害，易伤", effect)
    
    def _create_poison_stab(self):
        """创建毒刺卡（盗贼）"""
        def effect(player, enemy, card):
            damage = 4 if not card.upgraded else 6
            damage += player.strength
            enemy.take_damage(damage)
            enemy.poison = (enemy.poison or 0) + 3
            return True
        return Card("毒刺", CardType.ATTACK, 1, "造成4伤害，3层毒", effect)
    
    def _create_fireball(self):
        """创建火球卡（法师）"""
        def effect(player, enemy, card):
            damage = 12 if not card.upgraded else 16
            enemy.take_damage(damage)
            return True
        return Card("火球", CardType.ATTACK, 2, "造成12伤害", effect)
    
    def draw_cards(self, count: int = 5):
        """抽牌"""
        for _ in range(count):
            if not self.deck:
                # 牌库空了，洗牌弃牌堆
                if self.discard_pile:
                    self.deck = self.discard_pile.copy()
                    self.discard_pile.clear()
                    random.shuffle(self.deck)
                else:
                    break
            
            if self.deck:
                card = self.deck.pop(0)
                self.hand.append(card)
    
    def play_card(self, card: Card, enemy):
        """使用卡牌"""
        if card.cost > self.energy:
            return False
        
        # 检查卡牌是否有效果函数
        if card.effect_func:
            result = card.play(self, enemy)
            if not result:
                return False
        elif card.type == CardType.POWER:
            # 能力卡即使没有效果函数也允许使用（可能是被动效果）
            pass
        else:
            # 其他卡牌必须有效果函数
            return False
        
        self.energy -= card.cost
        self.hand.remove(card)
        
        if card.exhaust:
            self.exhaust_pile.append(card)
        else:
            self.discard_pile.append(card)
        return True
    
    def gain_armor(self, amount: int):
        """获得护甲"""
        self.armor += amount
    
    def take_damage(self, amount: int):
        """受到伤害"""
        if self.armor > 0:
            blocked = min(self.armor, amount)
            self.armor -= blocked
            amount -= blocked
        
        self.hp -= amount
        if self.hp < 0:
            self.hp = 0
        return self.hp <= 0
    
    def end_turn(self):
        """结束回合"""
        # 弃掉手牌
        self.discard_pile.extend(self.hand)
        self.hand.clear()
        
        # 清除护甲（除非有保留效果）
        if not self.block_retain:
            self.armor = 0
        
        # 重置能量
        self.energy = self.max_energy
    
    def start_turn(self):
        """开始回合"""
        draw_count = 5
        # 检查遗物效果
        if "扭曲齿轮" in self.relics:
            draw_count += 1
        self.draw_cards(draw_count)


class Enemy:
    """敌人类"""
    
    def __init__(self, name: str, max_hp: int, pattern: List[Dict]):
        """
        初始化敌人
        
        Args:
            name: 敌人名称
            max_hp: 最大生命值
            pattern: 行为模式列表 [{"type": "attack", "value": 6}, ...]
        """
        self.name = name
        self.max_hp = max_hp
        self.hp = max_hp
        self.pattern = pattern
        self.pattern_index = 0
        self.current_intent = None
        self.armor = 0  # 护甲
        self.vulnerable = 0  # 易伤层数
        self.poison = 0  # 毒层数
        self.weak = 0  # 虚弱层数
    
    def get_intent(self):
        """获取当前意图"""
        if not self.pattern:
            return {"type": "attack", "value": 6}
        
        intent = self.pattern[self.pattern_index % len(self.pattern)]
        self.current_intent = intent
        return intent
    
    def execute_action(self, player):
        """执行行动"""
        if not self.current_intent:
            self.get_intent()
        
        intent = self.current_intent
        action_type = intent.get("type", "attack")
        value = intent.get("value", 0)
        
        if action_type == "attack":
            damage = value
            if self.weak > 0:
                damage = int(damage * 0.75)
            player.take_damage(damage)
        elif action_type == "defend":
            self.armor = (self.armor or 0) + value
        elif action_type == "buff":
            # 强化效果
            pass
        
        # 移动到下一个模式
        self.pattern_index += 1
        
        # 应用状态效果（在回合结束时）
        if self.poison > 0:
            self.take_damage(self.poison)
            self.poison -= 1
        
        # 状态效果衰减
        if self.vulnerable > 0:
            self.vulnerable -= 1
        if self.weak > 0:
            self.weak -= 1
    
    def take_damage(self, amount: int):
        """受到伤害"""
        if self.vulnerable > 0:
            amount = int(amount * 1.5)
        
        # 护甲吸收伤害
        if self.armor > 0:
            blocked = min(self.armor, amount)
            self.armor -= blocked
            amount -= blocked
        
        self.hp -= amount
        if self.hp < 0:
            self.hp = 0
        return self.hp <= 0


class CardRoguelike(BaseGame):
    """卡牌Roguelike游戏类"""
    
    GAME_NAME = "卡牌Roguelike"
    
    def __init__(self, screen: pygame.Surface, clock: pygame.time.Clock):
        """初始化游戏"""
        super().__init__(screen, clock)
        
        # 游戏状态
        self.state = "menu"  # menu, class_select, map, battle, event, shop, rest, deck_view
        self.player = None
        self.current_enemy = None
        self.selected_card = None
        self.battle_won = False
        
        # 地图相关
        self.current_floor = 1
        self.map_nodes = []
        self.current_node = 0
        self.selected_class = None
        
        # 奖励相关
        self.reward_cards = []  # 奖励卡牌选择
        self.reward_relics = []  # 奖励遗物选择
        
        # 商店相关
        self.gold = 100  # 玩家金币
        
        # 字体
        self.font_large = get_chinese_font(36)
        self.font_medium = get_chinese_font(24)
        self.font_small = get_chinese_font(18)
        
        # 加载战斗背景图
        self.battle_backgrounds = {}
        self.current_background = None
        self._load_backgrounds()
        
        # 初始化菜单
        self._init_menu()
    
    def _init_menu(self):
        """初始化菜单"""
        self.state = "class_select"
    
    def _load_backgrounds(self):
        """加载战斗背景图"""
        import os
        background_names = ["dungeon", "void", "ruins", "magical", "forest"]
        background_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "backgrounds")
        
        for name in background_names:
            filepath = os.path.join(background_dir, f"{name}.png")
            if os.path.exists(filepath):
                try:
                    bg = pygame.image.load(filepath).convert()
                    # 缩放背景图以匹配屏幕尺寸
                    bg = pygame.transform.scale(bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
                    self.battle_backgrounds[name] = bg
                except Exception as e:
                    print(f"无法加载背景图 {filepath}: {e}")
        
        # 如果没有加载到任何背景图，使用默认背景
        if not self.battle_backgrounds:
            print("警告: 未找到背景图，将使用默认背景")
    
    def _select_battle_background(self, enemy_name: str = None):
        """根据敌人类型选择战斗背景"""
        # 根据敌人名称选择背景（可以扩展）
        background_mapping = {
            "哥布林": "dungeon",
            "兽人": "ruins",
            "骷髅": "void",
            "法师": "magical",
            "精英": "ruins",
            "Boss": "magical",
        }
        
        if enemy_name and enemy_name in background_mapping:
            bg_name = background_mapping[enemy_name]
        else:
            # 随机选择背景
            bg_name = random.choice(list(self.battle_backgrounds.keys())) if self.battle_backgrounds else None
        
        self.current_background = self.battle_backgrounds.get(bg_name) if bg_name else None
    
    def _generate_map(self, floor: int):
        """生成地图"""
        # 简单的地图生成：固定路径
        node_types = ["battle", "battle", "elite", "rest", "battle", "shop", "boss"]
        self.map_nodes = []
        
        for i, node_type in enumerate(node_types):
            self.map_nodes.append({
                "type": node_type,
                "visited": False,
                "index": i
            })
    
    def _start_map(self, class_name: str):
        """开始地图"""
        self.selected_class = class_name
        self.player = Player(class_name)
        self.current_floor = 1
        self._generate_map(self.current_floor)
        self.current_node = 0
        self.state = "map"
    
    def _apply_relic(self, relic_name: str):
        """应用遗物效果（立即生效的效果）"""
        if relic_name == "燃烧之血":
            # 效果在战斗结束时应用（在战斗胜利时处理）
            if self.player and self.player.hp > 0:
                self.player.hp = min(self.player.hp + 6, self.player.max_hp)
        elif relic_name == "毒药瓶":
            # 效果在战斗开始时应用（在_start_battle中处理）
            pass
        elif relic_name == "扭曲齿轮":
            # 每回合额外抽1张牌（在start_turn中处理）
            pass
    
    def _enter_node(self, node_index: int):
        """进入节点"""
        if node_index >= len(self.map_nodes):
            return
        
        node = self.map_nodes[node_index]
        node["visited"] = True
        self.current_node = node_index
        
        node_type = node["type"]
        
        if node_type == "battle":
            # 随机选择敌人类型
            enemy_types = ["goblin", "archer", "slime"]
            enemy_type = random.choice(enemy_types)
            self._start_battle(enemy_type, self.selected_class)
        elif node_type == "elite":
            # 精英战斗
            self._start_battle("goblin", self.selected_class)  # 暂时用普通敌人
        elif node_type == "rest":
            self.state = "rest"
        elif node_type == "shop":
            self.state = "shop"
        elif node_type == "boss":
            # 首领战斗
            self._start_battle("goblin", self.selected_class)  # 暂时用普通敌人
    
    def _draw_map(self):
        """绘制地图界面"""
        self.screen.fill(COLOR_BACKGROUND)
        
        # 显示层数和当前位置
        title_text = self.font_large.render(f"第 {self.current_floor} 层", True, COLOR_TEXT)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
        self.screen.blit(title_text, title_rect)
        
        # 显示当前位置信息
        position_text = self.font_medium.render(
            f"当前位置: {self.current_node + 1}/{len(self.map_nodes)}", 
            True, COLOR_TEXT
        )
        position_rect = position_text.get_rect(center=(SCREEN_WIDTH // 2, 85))
        self.screen.blit(position_text, position_rect)
        
        # 绘制查看牌库按钮
        deck_button_width = 150
        deck_button_height = 40
        deck_button_x = SCREEN_WIDTH - deck_button_width - 20
        deck_button_y = SCREEN_HEIGHT - deck_button_height - 20
        deck_button_rect = pygame.Rect(deck_button_x, deck_button_y, deck_button_width, deck_button_height)
        
        # 按钮背景
        pygame.draw.rect(self.screen, (60, 100, 150), deck_button_rect)
        pygame.draw.rect(self.screen, COLOR_TEXT, deck_button_rect, 2)
        
        # 按钮文字
        deck_button_text = self.font_small.render("查看牌库 (D)", True, COLOR_TEXT)
        deck_text_rect = deck_button_text.get_rect(center=deck_button_rect.center)
        self.screen.blit(deck_button_text, deck_text_rect)
        
        # 绘制节点
        node_y = 150
        node_spacing = 100
        
        for i, node in enumerate(self.map_nodes):
            x = 100 + i * node_spacing
            y = node_y
            
            # 节点颜色和大小
            if node["visited"]:
                color = (100, 100, 100)  # 已访问：灰色
                radius = 25
            elif i == self.current_node:
                color = (255, 255, 0)  # 当前节点：黄色（高亮）
                radius = 30  # 当前节点更大
            else:
                color = (150, 150, 150)  # 未访问：浅灰
                radius = 25
            
            # 节点类型图标
            node_type = node["type"]
            if node_type == "battle":
                icon_text = "⚔"
            elif node_type == "elite":
                icon_text = "★"
            elif node_type == "rest":
                icon_text = "💤"
            elif node_type == "shop":
                icon_text = "💰"
            elif node_type == "boss":
                icon_text = "👑"
            else:
                icon_text = "?"
            
            # 绘制节点
            node_rect = pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)
            
            # 当前节点添加高亮效果（外圈光晕）
            if i == self.current_node:
                # 外圈光晕（多层）
                for glow_radius in range(radius + 5, radius + 12, 2):
                    alpha = max(0, 80 - (glow_radius - radius) * 15)
                    # 使用半透明圆圈
                    glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
                    glow_color = (*color, alpha)
                    pygame.draw.circle(glow_surface, glow_color, (glow_radius, glow_radius), glow_radius)
                    self.screen.blit(glow_surface, (x - glow_radius, y - glow_radius))
            
            pygame.draw.circle(self.screen, color, (x, y), radius)
            pygame.draw.circle(self.screen, COLOR_TEXT, (x, y), radius, 2)
            
            # 当前节点添加额外标识（闪烁边框）
            if i == self.current_node:
                # 使用pygame时钟实现闪烁效果
                flash = (pygame.time.get_ticks() // 500) % 2
                if flash:
                    pygame.draw.circle(self.screen, (255, 200, 0), (x, y), radius + 3, 3)
            
            # 当前节点添加额外标识
            if i == self.current_node:
                # 绘制闪烁的边框
                import time
                flash = int(time.time() * 2) % 2
                if flash:
                    pygame.draw.circle(self.screen, (255, 200, 0), (x, y), radius + 3, 3)
            
            # 节点图标
            icon_surface = self.font_medium.render(icon_text, True, COLOR_TEXT)
            icon_rect = icon_surface.get_rect(center=(x, y))
            self.screen.blit(icon_surface, icon_rect)
            
            # 连接线（到下一个节点）
            if i < len(self.map_nodes) - 1:
                next_x = 100 + (i + 1) * node_spacing
                pygame.draw.line(self.screen, (100, 100, 100), (x + 25, y), (next_x - 25, y), 2)
        
        # 玩家状态
        if self.player:
            status_y = node_y + 100
            hp_text = self.font_medium.render(f"HP: {self.player.hp}/{self.player.max_hp}", True, COLOR_HP)
            self.screen.blit(hp_text, (50, status_y))
            
            if self.player.relics:
                relic_text = self.font_small.render(f"遗物: {', '.join(self.player.relics)}", True, COLOR_TEXT)
                self.screen.blit(relic_text, (50, status_y + 30))
        
        # 提示
        hint_text = self.font_small.render("点击节点进入，按 ESC 返回菜单", True, COLOR_TEXT)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        self.screen.blit(hint_text, hint_rect)
    
    def _draw_rest(self):
        """绘制休息界面"""
        self.screen.fill(COLOR_BACKGROUND)
        
        title_text = self.font_large.render("休息处", True, COLOR_TEXT)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        if not self.player:
            return
        
        # 选项按钮
        options = [
            ("回复30% HP", "heal"),
            ("升级一张卡牌", "upgrade"),
        ]
        
        option_y = 200
        for i, (option_text, option_type) in enumerate(options):
            y = option_y + i * 80
            button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, y, 300, 60)
            
            pygame.draw.rect(self.screen, (50, 50, 50), button_rect)
            pygame.draw.rect(self.screen, COLOR_TEXT, button_rect, 2)
            
            text_surface = self.font_medium.render(option_text, True, COLOR_TEXT)
            text_rect = text_surface.get_rect(center=button_rect.center)
            self.screen.blit(text_surface, text_rect)
        
        # 跳过按钮
        skip_text = self.font_medium.render("跳过 (ESC)", True, COLOR_TEXT)
        skip_rect = skip_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        self.screen.blit(skip_text, skip_rect)
    
    def _handle_rest_click(self, pos):
        """处理休息界面点击"""
        x, y = pos
        
        options = [
            ("回复30% HP", "heal"),
            ("升级一张卡牌", "upgrade"),
        ]
        
        option_y = 200
        for i, (option_text, option_type) in enumerate(options):
            button_y = option_y + i * 80
            button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, button_y, 300, 60)
            
            if button_rect.collidepoint(x, y):
                if option_type == "heal" and self.player:
                    heal_amount = int(self.player.max_hp * 0.3)
                    self.player.hp = min(self.player.hp + heal_amount, self.player.max_hp)
                elif option_type == "upgrade" and self.player:
                    # 升级卡牌（简化：升级第一张可升级的卡）
                    for card in self.player.deck:
                        if not card.upgraded:
                            card.upgrade()
                            break
                
                # 返回地图
                if self.current_node < len(self.map_nodes) - 1:
                    self.current_node += 1
                    self._enter_node(self.current_node)
                else:
                    self.state = "map"
                break
    
    def _draw_shop(self):
        """绘制商店界面"""
        self.screen.fill(COLOR_BACKGROUND)
        
        title_text = self.font_large.render("商店", True, COLOR_TEXT)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
        self.screen.blit(title_text, title_rect)
        
        if not self.player:
            return
        
        # 显示金币
        if not hasattr(self, 'gold'):
            self.gold = 100
        gold_text = self.font_medium.render(f"金币: {self.gold}", True, (255, 200, 50))
        self.screen.blit(gold_text, (50, 100))
        
        # 商店物品（简化版）
        shop_items = [
            ("卡牌: 重击", 50, "card", "重击"),
            ("卡牌: 防御", 50, "card", "防御"),
            ("遗物: 燃烧之血", 150, "relic", "燃烧之血"),
        ]
        
        item_y = 150
        for i, (item_name, price, item_type, item_id) in enumerate(shop_items):
            y = item_y + i * 60
            # 检查是否已购买（简化：遗物已拥有则不显示）
            can_buy = True
            if item_type == "relic" and self.player and item_id in self.player.relics:
                can_buy = False
            
            # 检查是否有足够金币
            if self.gold < price:
                color = (150, 150, 150)  # 灰色：买不起
            elif not can_buy:
                color = (200, 100, 100)  # 红色：已拥有
            else:
                color = COLOR_TEXT  # 正常颜色
            
            item_text = self.font_small.render(f"{item_name} - {price}金币", True, color)
            item_rect = pygame.Rect(100, y, 400, 30)
            self.screen.blit(item_text, (100, y))
            
            # 绘制可点击区域（用于测试）
            if can_buy and self.gold >= price:
                pygame.draw.rect(self.screen, (100, 100, 100), item_rect, 1)
        
        # 离开按钮
        leave_text = self.font_medium.render("离开 (ESC)", True, COLOR_TEXT)
        leave_rect = leave_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        self.screen.blit(leave_text, leave_rect)
    
    def _handle_shop_click(self, pos):
        """处理商店点击"""
        x, y = pos
        
        # 检查是否点击了离开按钮
        leave_text = self.font_medium.render("离开 (ESC)", True, COLOR_TEXT)
        leave_rect = leave_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        if leave_rect.collidepoint(x, y):
            self.state = "map"
            return
        
        if not self.player:
            return
        
        # 商店物品
        shop_items = [
            ("卡牌: 重击", 50, "card", "重击"),
            ("卡牌: 防御", 50, "card", "防御"),
            ("遗物: 燃烧之血", 150, "relic", "燃烧之血"),
        ]
        
        item_y = 150
        for i, (item_name, price, item_type, item_id) in enumerate(shop_items):
            item_y_pos = item_y + i * 60
            item_rect = pygame.Rect(100, item_y_pos, 400, 30)
            
            if item_rect.collidepoint(x, y):
                # 检查是否已拥有（遗物）
                if item_type == "relic" and item_id in self.player.relics:
                    return  # 已拥有，不能购买
                
                # 检查金币
                if self.gold < price:
                    return  # 金币不足
                
                # 购买物品
                self.gold -= price
                if item_type == "card":
                    # 添加卡牌到卡组
                    if item_id == "重击":
                        def effect(player, enemy, card):
                            damage = 15 + player.strength
                            enemy.take_damage(damage)
                            return True
                        card = Card("重击", CardType.ATTACK, 2, "造成15伤害", effect)
                    elif item_id == "防御":
                        def effect(player, enemy, card):
                            armor = 5 + player.dexterity
                            player.gain_armor(armor)
                            return True
                        card = Card("防御", CardType.SKILL, 1, "获得5护甲", effect)
                    self.player.deck.append(card)
                elif item_type == "relic":
                    # 添加遗物到玩家
                    if item_id not in self.player.relics:
                        self.player.relics.append(item_id)
                    # 应用遗物效果
                    self._apply_relic(item_id)
                break
    
    def _create_enemy(self, enemy_type: str = "goblin"):
        """创建敌人"""
        enemies = {
            "goblin": Enemy("地精战士", 40, [
                {"type": "attack", "value": 6},
                {"type": "defend", "value": 5},
                {"type": "attack", "value": 6}
            ]),
            "archer": Enemy("地精射手", 30, [
                {"type": "attack", "value": 4},
                {"type": "buff", "value": 2},  # 上毒
                {"type": "attack", "value": 4}
            ]),
            "slime": Enemy("史莱姆", 50, [
                {"type": "attack", "value": 3},
                {"type": "buff", "value": 0},  # 分裂
                {"type": "attack", "value": 3}
            ])
        }
        return enemies.get(enemy_type, enemies["goblin"])
    
    def _start_battle(self, enemy_type: str = "goblin", class_name: str = None):
        """开始战斗"""
        self.state = "battle"
        if not self.player and class_name:
            self.player = Player(class_name)
        elif not self.player:
            self.player = Player(self.selected_class or "战士")
        
        self.current_enemy = self._create_enemy(enemy_type)
        
        # 应用遗物效果（战斗开始）
        if self.player and "毒药瓶" in self.player.relics:
            self.current_enemy.poison = (self.current_enemy.poison or 0) + 3
        
        # 新战斗开始时恢复能量并抽牌
        self.player.energy = self.player.max_energy
        self.player.start_turn()
        self.current_enemy.get_intent()
        self.battle_won = False
        self.selected_card = None
        
        # 选择战斗背景
        self._select_battle_background(self.current_enemy.name if self.current_enemy else None)
    
    def _draw_card(self, card: Card, x: int, y: int, selected: bool = False):
        """绘制卡牌"""
        # 卡牌背景
        color = COLOR_CARD_BG
        if card.type == CardType.ATTACK:
            color = COLOR_CARD_ATTACK
        elif card.type == CardType.SKILL:
            color = COLOR_CARD_SKILL
        elif card.type == CardType.POWER:
            color = COLOR_CARD_POWER
        elif card.type == CardType.CURSE:
            color = COLOR_CARD_CURSE
        
        if selected:
            # 选中时高亮
            pygame.draw.rect(self.screen, (255, 255, 0), 
                           (x - 2, y - 2, CARD_WIDTH + 4, CARD_HEIGHT + 4))
        
        pygame.draw.rect(self.screen, color, (x, y, CARD_WIDTH, CARD_HEIGHT))
        pygame.draw.rect(self.screen, COLOR_TEXT, (x, y, CARD_WIDTH, CARD_HEIGHT), 2)
        
        # 卡牌名称
        name_text = self.font_small.render(card.name, True, COLOR_TEXT)
        self.screen.blit(name_text, (x + 5, y + 5))
        
        # 能量消耗
        cost_text = self.font_medium.render(str(card.cost), True, COLOR_ENERGY)
        cost_rect = cost_text.get_rect(center=(x + CARD_WIDTH - 15, y + 15))
        self.screen.blit(cost_text, cost_rect)
        
        # 卡牌描述
        desc_lines = self._wrap_text(card.description, CARD_WIDTH - 10)
        for i, line in enumerate(desc_lines[:3]):  # 最多3行
            desc_text = self.font_small.render(line, True, COLOR_TEXT)
            self.screen.blit(desc_text, (x + 5, y + 40 + i * 20))
    
    def _wrap_text(self, text: str, max_width: int) -> List[str]:
        """文本换行"""
        words = text
        lines = []
        current_line = ""
        
        for char in words:
            test_line = current_line + char
            test_surface = self.font_small.render(test_line, True, COLOR_TEXT)
            if test_surface.get_width() <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = char
        
        if current_line:
            lines.append(current_line)
        
        return lines if lines else [text]
    
    def _draw_battle(self):
        """绘制战斗界面"""
        # 绘制背景图或默认背景
        if self.current_background:
            self.screen.blit(self.current_background, (0, 0))
        else:
            self.screen.fill(COLOR_BACKGROUND)
        
        if not self.player or not self.current_enemy:
            return
        
        # 绘制玩家角色（左侧）
        player_x = 150
        player_y = 200
        player_size = 80
        
        # 玩家角色背景框
        player_bg_rect = pygame.Rect(player_x - player_size // 2 - 10, player_y - player_size // 2 - 10,
                                     player_size + 20, player_size + 20)
        pygame.draw.rect(self.screen, COLOR_PLAYER, player_bg_rect)
        pygame.draw.rect(self.screen, COLOR_TEXT, player_bg_rect, 3)
        
        # 玩家角色图标（简单的矩形表示）
        player_icon_rect = pygame.Rect(player_x - player_size // 2, player_y - player_size // 2,
                                       player_size, player_size)
        pygame.draw.rect(self.screen, (80, 120, 160), player_icon_rect)
        pygame.draw.rect(self.screen, COLOR_TEXT, player_icon_rect, 2)
        
        # 玩家职业标识
        class_text = self.font_small.render(self.player.class_name, True, COLOR_TEXT)
        class_rect = class_text.get_rect(center=(player_x, player_y))
        self.screen.blit(class_text, class_rect)
        
        # 绘制玩家状态（在角色下方）
        status_y = player_y + player_size // 2 + 20
        hp_text = self.font_medium.render(f"HP: {self.player.hp}/{self.player.max_hp}", True, COLOR_HP)
        self.screen.blit(hp_text, (player_x - 60, status_y))
        
        energy_text = self.font_medium.render(f"能量: {self.player.energy}/{self.player.max_energy}", True, COLOR_ENERGY)
        self.screen.blit(energy_text, (player_x - 60, status_y + 25))
        
        if self.player.armor > 0:
            armor_text = self.font_medium.render(f"护甲: {self.player.armor}", True, COLOR_ARMOR)
            self.screen.blit(armor_text, (player_x - 60, status_y + 50))
        
        # 绘制敌人（右侧，确保在屏幕内）
        enemy_x = SCREEN_WIDTH - 200
        enemy_y = 200
        enemy_size = 80
        
        # 敌人背景框
        enemy_bg_rect = pygame.Rect(enemy_x - enemy_size // 2 - 10, enemy_y - enemy_size // 2 - 10,
                                   enemy_size + 20, enemy_size + 20)
        pygame.draw.rect(self.screen, COLOR_ENEMY, enemy_bg_rect)
        pygame.draw.rect(self.screen, COLOR_TEXT, enemy_bg_rect, 3)
        
        # 敌人图标（简单的矩形表示）
        enemy_icon_rect = pygame.Rect(enemy_x - enemy_size // 2, enemy_y - enemy_size // 2,
                                      enemy_size, enemy_size)
        pygame.draw.rect(self.screen, (180, 80, 80), enemy_icon_rect)
        pygame.draw.rect(self.screen, COLOR_TEXT, enemy_icon_rect, 2)
        
        # 敌人名称
        enemy_name_text = self.font_small.render(self.current_enemy.name, True, COLOR_TEXT)
        enemy_name_rect = enemy_name_text.get_rect(center=(enemy_x, enemy_y))
        self.screen.blit(enemy_name_text, enemy_name_rect)
        
        # 绘制敌人状态（在敌人下方）
        enemy_status_y = enemy_y + enemy_size // 2 + 20
        enemy_hp = self.font_medium.render(f"HP: {self.current_enemy.hp}/{self.current_enemy.max_hp}", True, COLOR_HP)
        self.screen.blit(enemy_hp, (enemy_x - 60, enemy_status_y))
        
        if self.current_enemy.armor > 0:
            enemy_armor_text = self.font_medium.render(f"护甲: {self.current_enemy.armor}", True, COLOR_ARMOR)
            self.screen.blit(enemy_armor_text, (enemy_x - 60, enemy_status_y + 25))
        
        # 绘制敌人意图（在敌人上方）
        if self.current_enemy.current_intent:
            intent = self.current_enemy.current_intent
            intent_type = intent.get("type", "attack")
            intent_value = intent.get("value", 0)
            
            intent_y = enemy_y - enemy_size // 2 - 40
            intent_bg_rect = pygame.Rect(enemy_x - 80, intent_y - 15, 160, 30)
            pygame.draw.rect(self.screen, (100, 50, 50), intent_bg_rect)
            pygame.draw.rect(self.screen, COLOR_TEXT, intent_bg_rect, 2)
            
            if intent_type == "attack":
                intent_text = self.font_small.render(f"意图: 攻击 {intent_value}", True, COLOR_TEXT)
            elif intent_type == "defend":
                intent_text = self.font_small.render(f"意图: 防御 {intent_value}", True, COLOR_TEXT)
            else:
                intent_text = self.font_small.render(f"意图: {intent_type}", True, COLOR_TEXT)
            
            intent_text_rect = intent_text.get_rect(center=intent_bg_rect.center)
            self.screen.blit(intent_text, intent_text_rect)
        
        # 绘制手牌
        hand_start_x = (SCREEN_WIDTH - len(self.player.hand) * (CARD_WIDTH + 10)) // 2
        for i, card in enumerate(self.player.hand):
            x = hand_start_x + i * (CARD_WIDTH + 10)
            selected = (card == self.selected_card)
            self._draw_card(card, x, HAND_Y, selected)
        
        # 绘制结束回合按钮（更大更明显，确保在屏幕内）
        button_width = 200
        button_height = 50
        button_x = SCREEN_WIDTH - button_width - 30
        button_y = SCREEN_HEIGHT - button_height - 30
        button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
        
        # 按钮背景
        button_color = (70, 130, 180) if self.player.energy == 0 else (50, 50, 50)
        pygame.draw.rect(self.screen, button_color, button_rect)
        pygame.draw.rect(self.screen, COLOR_TEXT, button_rect, 3)
        
        # 按钮文字
        end_turn_text = self.font_medium.render("结束回合 (Space)", True, COLOR_TEXT)
        text_rect = end_turn_text.get_rect(center=button_rect.center)
        self.screen.blit(end_turn_text, text_rect)
        
        # 如果能量为0，显示提示
        if self.player.energy == 0:
            hint_text = self.font_small.render("能量已耗尽，点击按钮或按空格结束回合", True, (255, 200, 50))
            hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, button_y - 30))
            self.screen.blit(hint_text, hint_rect)
        
        # 绘制查看牌库按钮（在左上角）
        deck_button_width = 150
        deck_button_height = 40
        deck_button_x = 10
        deck_button_y = 10
        deck_button_rect = pygame.Rect(deck_button_x, deck_button_y, deck_button_width, deck_button_height)
        
        # 按钮背景
        pygame.draw.rect(self.screen, (60, 100, 150), deck_button_rect)
        pygame.draw.rect(self.screen, COLOR_TEXT, deck_button_rect, 2)
        
        # 按钮文字
        deck_button_text = self.font_small.render("查看牌库 (D)", True, COLOR_TEXT)
        deck_text_rect = deck_button_text.get_rect(center=deck_button_rect.center)
        self.screen.blit(deck_button_text, deck_text_rect)
    
    def _draw_class_select(self):
        """绘制职业选择界面"""
        self.screen.fill(COLOR_BACKGROUND)
        
        title_text = self.font_large.render("选择职业", True, COLOR_TEXT)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        classes = ["战士", "盗贼", "法师"]
        class_y = 200
        
        for i, class_name in enumerate(classes):
            y = class_y + i * 120
            button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, y, 200, 80)
            
            # 绘制按钮
            pygame.draw.rect(self.screen, (50, 50, 50), button_rect)
            pygame.draw.rect(self.screen, COLOR_TEXT, button_rect, 2)
            
            # 职业名称
            class_text = self.font_medium.render(class_name, True, COLOR_TEXT)
            text_rect = class_text.get_rect(center=button_rect.center)
            self.screen.blit(class_text, text_rect)
    
    def _handle_battle_input(self):
        """处理战斗输入（结束回合）"""
        if not self.player or not self.current_enemy:
            return
        
        # 先让敌人行动（在清除护甲之前，这样护甲可以保护玩家）
        self.current_enemy.execute_action(self.player)
        
        # 检查游戏结束
        if self.player.hp <= 0:
            self.state = "game_over"
            return
        
        if self.current_enemy.hp <= 0:
            self.battle_won = True
            # 应用遗物效果（战斗结束）
            if "燃烧之血" in self.player.relics:
                self.player.hp = min(self.player.hp + 6, self.player.max_hp)
            # 清空奖励列表，准备生成新奖励
            self.reward_cards = []
            self.reward_relics = []
            self.state = "battle_reward"
            return
        
        # 结束玩家回合（在敌人行动之后，清除护甲）
        self.player.end_turn()
        
        # 玩家新回合
        self.player.start_turn()
        self.current_enemy.get_intent()
    
    def _handle_battle_click(self, pos):
        """处理战斗点击"""
        if not self.player:
            return
        
        x, y = pos
        
        # 先检查结束回合按钮（优先级最高，避免被卡牌点击拦截）
        button_width = 200
        button_height = 50
        button_x = SCREEN_WIDTH - button_width - 30
        button_y = SCREEN_HEIGHT - button_height - 30
        button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
        if button_rect.collidepoint(x, y):
            self._handle_battle_input()
            return  # 点击按钮后直接返回，不处理其他点击
        
        # 检查是否点击了卡牌
        hand_start_x = (SCREEN_WIDTH - len(self.player.hand) * (CARD_WIDTH + 10)) // 2
        for i, card in enumerate(self.player.hand):
            card_x = hand_start_x + i * (CARD_WIDTH + 10)
            card_rect = pygame.Rect(card_x, HAND_Y, CARD_WIDTH, CARD_HEIGHT)
            
            if card_rect.collidepoint(x, y):
                # 尝试使用卡牌
                if self.player.play_card(card, self.current_enemy):
                    self.selected_card = None
                    # 检查战斗结果
                    if self.current_enemy.hp <= 0:
                        self.battle_won = True
                        # 应用遗物效果（战斗结束）
                        if "燃烧之血" in self.player.relics:
                            self.player.hp = min(self.player.hp + 6, self.player.max_hp)
                        # 清空奖励列表，准备生成新奖励
                        self.reward_cards = []
                        self.reward_relics = []
                        self.state = "battle_reward"
                    elif self.player.hp <= 0:
                        self.state = "game_over"
                else:
                    self.selected_card = card
                break
    
    def _generate_reward_cards(self, count: int = 3):
        """生成奖励卡牌"""
        # 基础卡牌池
        common_cards = [
            ("重击", CardType.ATTACK, 2, "造成15伤害"),
            ("燃烧", CardType.POWER, 1, "每回合造成3火伤"),
            ("旋风斩", CardType.ATTACK, 2, "对所有敌人造成5伤害"),
        ]
        
        self.reward_cards = []
        for _ in range(count):
            # 随机选择卡牌类型
            card_choice = random.choice(["重击", "燃烧", "旋风斩"])
            
            if card_choice == "重击":
                def effect(player, enemy, card):
                    damage = 15
                    damage += player.strength
                    enemy.take_damage(damage)
                    return True
                card = Card("重击", CardType.ATTACK, 2, "造成15伤害", effect)
            elif card_choice == "燃烧":
                def effect(player, enemy, card):
                    # 能力卡：造成3火伤
                    enemy.take_damage(3)
                    return True
                card = Card("燃烧", CardType.POWER, 1, "造成3火伤", effect)
            elif card_choice == "旋风斩":
                def effect(player, enemy, card):
                    # 对所有敌人造成5伤害（当前只有一个敌人）
                    damage = 5 + player.strength
                    enemy.take_damage(damage)
                    return True
                card = Card("旋风斩", CardType.ATTACK, 2, "对所有敌人造成5伤害", effect)
            
            self.reward_cards.append(card)
    
    def _generate_reward_relics(self, count: int = 1):
        """生成奖励遗物"""
        relics = [
            ("燃烧之血", "战斗结束回复6HP"),
            ("毒药瓶", "每场战斗开始给敌人上3层毒"),
            ("扭曲齿轮", "每回合额外抽1张牌"),
        ]
        
        self.reward_relics = []
        for _ in range(count):
            relic = random.choice(relics)
            self.reward_relics.append(relic)
    
    def _draw_battle_reward(self):
        """绘制战斗奖励界面"""
        self.screen.fill(COLOR_BACKGROUND)
        
        if not self.player:
            return
        
        title_text = self.font_large.render("战斗胜利！", True, COLOR_TEXT)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
        self.screen.blit(title_text, title_rect)
        
        # 生成奖励
        if not self.reward_cards:
            self._generate_reward_cards(3)
        
        # 显示奖励卡牌
        reward_y = 120
        reward_text = self.font_medium.render("选择一张卡牌加入卡组：", True, COLOR_TEXT)
        self.screen.blit(reward_text, (50, reward_y))
        
        card_start_x = 100
        for i, card in enumerate(self.reward_cards):
            x = card_start_x + i * (CARD_WIDTH + 20)
            self._draw_card(card, x, reward_y + 40)
        
        # 显示遗物奖励（如果有）
        if self.reward_relics:
            relic_y = reward_y + CARD_HEIGHT + 80
            relic_text = self.font_medium.render("选择遗物：", True, COLOR_TEXT)
            self.screen.blit(relic_text, (50, relic_y))
            
            for i, (relic_name, relic_desc) in enumerate(self.reward_relics):
                y = relic_y + 40 + i * 50
                relic_name_text = self.font_small.render(relic_name, True, COLOR_TEXT)
                self.screen.blit(relic_name_text, (100, y))
                relic_desc_text = self.font_small.render(relic_desc, True, (200, 200, 200))
                self.screen.blit(relic_desc_text, (250, y))
        
        # 跳过按钮（可点击）
        skip_text = self.font_medium.render("跳过 (ESC)", True, COLOR_TEXT)
        skip_rect = skip_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        # 绘制按钮背景
        button_bg = pygame.Rect(skip_rect.x - 10, skip_rect.y - 5, skip_rect.width + 20, skip_rect.height + 10)
        pygame.draw.rect(self.screen, (50, 50, 50), button_bg)
        pygame.draw.rect(self.screen, COLOR_TEXT, button_bg, 2)
        self.screen.blit(skip_text, skip_rect)
    
    def _handle_reward_click(self, pos):
        """处理奖励界面点击"""
        x, y = pos
        
        # 检查是否点击了跳过按钮
        skip_text = self.font_medium.render("跳过 (ESC)", True, COLOR_TEXT)
        skip_rect = skip_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        button_bg = pygame.Rect(skip_rect.x - 10, skip_rect.y - 5, skip_rect.width + 20, skip_rect.height + 10)
        if button_bg.collidepoint(x, y):
            # 跳过奖励，返回地图
            self.reward_cards = []
            self.reward_relics = []
            self.state = "map"
            return
        
        # 检查是否点击了卡牌
        reward_y = 120
        card_start_x = 100
        for i, card in enumerate(self.reward_cards):
            card_x = card_start_x + i * (CARD_WIDTH + 20)
            card_rect = pygame.Rect(card_x, reward_y + 40, CARD_WIDTH, CARD_HEIGHT)
            
            if card_rect.collidepoint(x, y):
                # 添加卡牌到卡组
                if self.player:
                    self.player.deck.append(card)
                    self.reward_cards.remove(card)
                    # 清空奖励列表
                    self.reward_cards = []
                    self.reward_relics = []
                    # 返回地图
                    self.state = "map"
                break
        
        # 检查是否点击了遗物
        if self.reward_relics:
            relic_y = reward_y + CARD_HEIGHT + 80
            for i, (relic_name, relic_desc) in enumerate(self.reward_relics):
                relic_y_pos = relic_y + 40 + i * 50
                relic_rect = pygame.Rect(100, relic_y_pos, 400, 30)
                
                if relic_rect.collidepoint(x, y):
                    # 添加遗物
                    if self.player:
                        self.player.relics.append(relic_name)
                        self.reward_relics.remove((relic_name, relic_desc))
                        # 应用遗物效果
                        self._apply_relic(relic_name)
                    # 清空奖励列表
                    self.reward_cards = []
                    self.reward_relics = []
                    # 返回地图
                    self.state = "map"
                    break
    
    def _draw_deck_view(self):
        """绘制牌库查看界面"""
        self.screen.fill(COLOR_BACKGROUND)
        
        if not self.player:
            return
        
        # 标题
        title_text = self.font_large.render("牌库查看", True, COLOR_TEXT)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 30))
        self.screen.blit(title_text, title_rect)
        
        # 收集所有卡牌（从牌库、手牌、弃牌堆、消耗堆）
        all_cards = []
        all_cards.extend(self.player.deck)
        all_cards.extend(self.player.hand)
        all_cards.extend(self.player.discard_pile)
        all_cards.extend(self.player.exhaust_pile)
        
        # 统计各类型卡牌数量
        card_stats = {
            "攻击": 0,
            "技能": 0,
            "能力": 0,
            "诅咒": 0
        }
        
        for card in all_cards:
            card_type_name = card.type.value
            card_stats[card_type_name] = card_stats.get(card_type_name, 0) + 1
        
        # 显示统计信息
        stats_y = 70
        stats_text = self.font_medium.render(
            f"总卡牌数: {len(all_cards)} | "
            f"攻击: {card_stats['攻击']} | "
            f"技能: {card_stats['技能']} | "
            f"能力: {card_stats['能力']} | "
            f"诅咒: {card_stats['诅咒']}",
            True, COLOR_TEXT
        )
        stats_rect = stats_text.get_rect(center=(SCREEN_WIDTH // 2, stats_y))
        self.screen.blit(stats_text, stats_rect)
        
        # 显示各堆的卡牌数量
        pile_info_y = stats_y + 35
        pile_text = self.font_small.render(
            f"牌库: {len(self.player.deck)} | "
            f"手牌: {len(self.player.hand)} | "
            f"弃牌堆: {len(self.player.discard_pile)} | "
            f"消耗堆: {len(self.player.exhaust_pile)}",
            True, (200, 200, 200)
        )
        pile_rect = pile_text.get_rect(center=(SCREEN_WIDTH // 2, pile_info_y))
        self.screen.blit(pile_text, pile_rect)
        
        # 按类型分类显示卡牌
        card_types = [
            ("攻击", CardType.ATTACK, COLOR_CARD_ATTACK),
            ("技能", CardType.SKILL, COLOR_CARD_SKILL),
            ("能力", CardType.POWER, COLOR_CARD_POWER),
            ("诅咒", CardType.CURSE, COLOR_CARD_CURSE)
        ]
        
        start_y = pile_info_y + 50
        card_start_x = 50
        cards_per_row = 8
        card_spacing_x = (SCREEN_WIDTH - card_start_x * 2) // cards_per_row
        
        current_y = start_y
        
        for type_name, card_type, type_color in card_types:
            # 筛选该类型的卡牌
            type_cards = [card for card in all_cards if card.type == card_type]
            
            if not type_cards:
                continue
            
            # 类型标题
            type_title = self.font_medium.render(f"{type_name} ({len(type_cards)})", True, type_color)
            self.screen.blit(type_title, (card_start_x, current_y))
            current_y += 35
            
            # 显示该类型的卡牌（按名称排序，相同卡牌合并显示数量）
            card_dict = {}
            for card in type_cards:
                card_key = card.name
                if card_key not in card_dict:
                    card_dict[card_key] = {
                        "card": card,
                        "count": 0,
                        "upgraded_count": 0
                    }
                if card.upgraded:
                    card_dict[card_key]["upgraded_count"] += 1
                else:
                    card_dict[card_key]["count"] += 1
            
            # 绘制卡牌（缩小版）
            card_display_width = min(card_spacing_x - 10, 100)
            card_display_height = int(card_display_width * 1.33)  # 保持比例
            
            row = 0
            col = 0
            
            for card_name, card_info in sorted(card_dict.items()):
                total_count = card_info["count"] + card_info["upgraded_count"]
                card = card_info["card"]
                
                x = card_start_x + col * card_spacing_x
                y = current_y + row * (card_display_height + 10)
                
                # 如果超出屏幕，换行
                if y + card_display_height > SCREEN_HEIGHT - 80:
                    row += 1
                    col = 0
                    y = current_y + row * (card_display_height + 10)
                    if row * (card_display_height + 10) > SCREEN_HEIGHT - 200:
                        break  # 超出屏幕，停止绘制
                
                # 绘制卡牌背景
                card_rect = pygame.Rect(x, y, card_display_width, card_display_height)
                pygame.draw.rect(self.screen, type_color, card_rect)
                pygame.draw.rect(self.screen, COLOR_TEXT, card_rect, 2)
                
                # 卡牌名称（缩小字体）
                name_font = get_chinese_font(12)
                name_text = name_font.render(card_name[:6], True, COLOR_TEXT)  # 限制长度
                name_rect = name_text.get_rect(center=(x + card_display_width // 2, y + 15))
                self.screen.blit(name_text, name_rect)
                
                # 能量消耗
                cost_font = get_chinese_font(14)
                cost_text = cost_font.render(str(card.cost), True, COLOR_TEXT)
                cost_rect = cost_text.get_rect(topleft=(x + 5, y + 5))
                self.screen.blit(cost_text, cost_rect)
                
                # 数量标识
                count_font = get_chinese_font(12)
                if card_info["upgraded_count"] > 0:
                    count_str = f"{total_count}(+{card_info['upgraded_count']})"
                else:
                    count_str = str(total_count) if total_count > 1 else ""
                
                if count_str:
                    count_text = count_font.render(count_str, True, (255, 255, 0))
                    count_rect = count_text.get_rect(bottomright=(x + card_display_width - 5, y + card_display_height - 5))
                    self.screen.blit(count_text, count_rect)
                
                # 升级标识
                if card_info["upgraded_count"] > 0:
                    upgrade_text = count_font.render("+", True, (255, 200, 0))
                    upgrade_rect = upgrade_text.get_rect(topright=(x + card_display_width - 5, y + 5))
                    self.screen.blit(upgrade_text, upgrade_rect)
                
                col += 1
                if col >= cards_per_row:
                    col = 0
                    row += 1
            
            current_y += (row + 1) * (card_display_height + 10) + 20
        
        # 返回按钮
        back_button_text = self.font_medium.render("返回 (ESC)", True, COLOR_TEXT)
        back_button_rect = back_button_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        button_bg = pygame.Rect(
            back_button_rect.x - 10, 
            back_button_rect.y - 5, 
            back_button_rect.width + 20, 
            back_button_rect.height + 10
        )
        pygame.draw.rect(self.screen, (50, 50, 50), button_bg)
        pygame.draw.rect(self.screen, COLOR_TEXT, button_bg, 2)
        self.screen.blit(back_button_text, back_button_rect)
    
    def _handle_deck_click(self, pos):
        """处理牌库查看界面点击"""
        x, y = pos
        
        # 检查返回按钮
        back_button_text = self.font_medium.render("返回 (ESC)", True, COLOR_TEXT)
        back_button_rect = back_button_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        button_bg = pygame.Rect(
            back_button_rect.x - 10, 
            back_button_rect.y - 5, 
            back_button_rect.width + 20, 
            back_button_rect.height + 10
        )
        
        if button_bg.collidepoint(x, y):
            # 返回到之前的状态（地图或战斗）
            if hasattr(self, '_previous_state'):
                self.state = self._previous_state
            else:
                self.state = "map"
    
    def _draw_game_over(self):
        """绘制游戏结束界面"""
        self.screen.fill(COLOR_BACKGROUND)
        
        title_text = self.font_large.render("游戏结束", True, COLOR_TEXT)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(title_text, title_rect)
        
        hint_text = self.font_medium.render("按 ESC 返回菜单", True, COLOR_TEXT)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(hint_text, hint_rect)
    
    def run(self) -> Optional[str]:
        """运行游戏主循环"""
        while self.running:
            # 处理所有事件（统一处理，避免事件被消耗）
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == "battle_reward":
                            # 奖励界面按ESC跳过，返回地图
                            self.reward_cards = []
                            self.reward_relics = []
                            self.state = "map"
                        elif self.state == "shop":
                            # 商店界面按ESC离开，返回地图
                            self.state = "map"
                        elif self.state == "deck_view":
                            # 牌库查看界面按ESC返回
                            if hasattr(self, '_previous_state'):
                                self.state = self._previous_state
                            else:
                                self.state = "map"
                        else:
                            return 'quit'
                    elif event.key == pygame.K_SPACE and self.state == "battle":
                        # 空格键结束回合
                        self._handle_battle_input()
                    elif event.key == pygame.K_d and self.player:
                        # 按D键打开牌库查看（在地图或战斗界面）
                        if self.state in ["map", "battle"]:
                            self._previous_state = self.state
                            self.state = "deck_view"
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # 左键
                        if self.state == "class_select":
                            # 职业选择
                            classes = ["战士", "盗贼", "法师"]
                            for i, class_name in enumerate(classes):
                                y = 200 + i * 120
                                button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, y, 200, 80)
                                if button_rect.collidepoint(event.pos):
                                    self._start_map(class_name)
                                    break
                        elif self.state == "map":
                            # 地图节点选择
                            node_y = 150
                            node_spacing = 100
                            for i, node in enumerate(self.map_nodes):
                                x = 100 + i * node_spacing
                                node_rect = pygame.Rect(x - 25, node_y - 25, 50, 50)
                                if node_rect.collidepoint(event.pos):
                                    if i >= self.current_node:
                                        self._enter_node(i)
                                    break
                        elif self.state == "battle":
                            # 先检查是否点击了查看牌库按钮
                            deck_button_width = 150
                            deck_button_height = 40
                            deck_button_x = 10
                            deck_button_y = 10
                            deck_button_rect = pygame.Rect(deck_button_x, deck_button_y, deck_button_width, deck_button_height)
                            
                            if deck_button_rect.collidepoint(event.pos) and self.player:
                                self._previous_state = "battle"
                                self.state = "deck_view"
                            else:
                                self._handle_battle_click(event.pos)
                        elif self.state == "battle_reward":
                            self._handle_reward_click(event.pos)
                        elif self.state == "rest":
                            self._handle_rest_click(event.pos)
                        elif self.state == "shop":
                            self._handle_shop_click(event.pos)
                        elif self.state == "deck_view":
                            self._handle_deck_click(event.pos)
                        elif self.state == "game_over":
                            # 点击任意位置返回菜单
                            self.state = "class_select"
            
            # 键盘输入处理已移至事件循环中（KEYDOWN事件）
            
            # 绘制
            if self.state == "class_select":
                self._draw_class_select()
            elif self.state == "map":
                self._draw_map()
            elif self.state == "battle":
                self._draw_battle()
            elif self.state == "battle_reward":
                self._draw_battle_reward()
            elif self.state == "rest":
                self._draw_rest()
            elif self.state == "shop":
                self._draw_shop()
            elif self.state == "deck_view":
                self._draw_deck_view()
            elif self.state == "game_over":
                self._draw_game_over()
            
            pygame.display.flip()
            self.clock.tick(60)
        
        return None
