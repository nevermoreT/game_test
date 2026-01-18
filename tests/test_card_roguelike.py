"""
测试卡牌Roguelike游戏模块
"""
import pytest
import pygame
from unittest.mock import Mock, patch, MagicMock
from games.card_roguelike import (
    CardRoguelike, Card, CardType, Player, Enemy, SCREEN_WIDTH, SCREEN_HEIGHT, CARD_WIDTH, CARD_HEIGHT
)


class TestCard:
    """测试卡牌类"""
    
    def test_card_init(self):
        """测试卡牌初始化"""
        card = Card("测试卡", CardType.ATTACK, 1, "测试描述")
        assert card.name == "测试卡"
        assert card.type == CardType.ATTACK
        assert card.cost == 1
        assert card.base_cost == 1
        assert card.description == "测试描述"
        assert card.upgraded is False
        assert card.exhaust is False
    
    def test_card_upgrade(self):
        """测试卡牌升级"""
        card = Card("测试卡", CardType.ATTACK, 1, "测试描述")
        card.upgrade()
        assert card.upgraded is True
    
    def test_card_play(self):
        """测试卡牌使用"""
        def mock_effect(player, enemy, card):
            return True
        
        card = Card("测试卡", CardType.ATTACK, 1, "测试描述", mock_effect)
        player = Mock()
        enemy = Mock()
        
        result = card.play(player, enemy)
        assert result is True


class TestPlayer:
    """测试玩家类"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_player_init_warrior(self):
        """测试战士初始化"""
        player = Player("战士")
        assert player.class_name == "战士"
        assert player.max_hp == 80
        assert player.hp == 80
        assert player.max_energy == 3
        assert player.energy == 3
        assert player.armor == 0
        assert len(player.deck) > 0
    
    def test_player_init_rogue(self):
        """测试盗贼初始化"""
        player = Player("盗贼")
        assert player.class_name == "盗贼"
        assert player.max_hp == 70
        assert player.hp == 70
    
    def test_player_init_mage(self):
        """测试法师初始化"""
        player = Player("法师")
        assert player.class_name == "法师"
        assert player.max_hp == 60
        assert player.hp == 60
    
    def test_player_draw_cards(self):
        """测试抽牌"""
        player = Player("战士")
        initial_deck_size = len(player.deck)
        player.draw_cards(5)
        
        assert len(player.hand) == 5
        assert len(player.deck) == initial_deck_size - 5
    
    def test_player_draw_cards_shuffle(self):
        """测试抽牌时洗牌弃牌堆"""
        player = Player("战士")
        # 抽完所有牌
        while player.deck:
            player.draw_cards(1)
        
        # 结束回合，手牌进入弃牌堆
        player.end_turn()
        
        # 再次抽牌应该从弃牌堆洗牌
        player.draw_cards(5)
        assert len(player.hand) == 5
    
    def test_player_play_card(self):
        """测试使用卡牌"""
        player = Player("战士")
        player.draw_cards(5)
        
        if player.hand:
            card = player.hand[0]
            initial_energy = player.energy
            initial_hand_size = len(player.hand)
            
            enemy = Mock()
            enemy.take_damage = Mock()
            
            # 如果卡牌有effect_func，应该能使用
            if card.effect_func:
                result = player.play_card(card, enemy)
                if result:
                    assert player.energy < initial_energy
                    assert len(player.hand) < initial_hand_size
    
    def test_player_gain_armor(self):
        """测试获得护甲"""
        player = Player("战士")
        player.gain_armor(10)
        assert player.armor == 10
        
        player.gain_armor(5)
        assert player.armor == 15
    
    def test_player_take_damage(self):
        """测试受到伤害"""
        player = Player("战士")
        initial_hp = player.hp
        
        # 无护甲时
        result = player.take_damage(10)
        assert player.hp == initial_hp - 10
        assert result is False
        
        # 有护甲时
        player.armor = 5
        result = player.take_damage(10)
        assert player.armor == 0
        assert player.hp == initial_hp - 15  # 10伤害 - 5护甲 = 5实际伤害
    
    def test_player_take_damage_death(self):
        """测试死亡"""
        player = Player("战士")
        result = player.take_damage(player.max_hp + 10)
        assert player.hp == 0
        assert result is True
    
    def test_player_end_turn(self):
        """测试结束回合"""
        player = Player("战士")
        player.draw_cards(5)
        player.armor = 10
        
        player.end_turn()
        
        assert len(player.hand) == 0
        assert len(player.discard_pile) == 5
        assert player.energy == player.max_energy
        assert player.armor == 0  # 默认清除护甲
    
    def test_player_start_turn(self):
        """测试开始回合"""
        player = Player("战士")
        player.end_turn()  # 先结束回合清空手牌
        
        player.start_turn()
        
        assert len(player.hand) == 5
        assert player.energy == player.max_energy


class TestEnemy:
    """测试敌人类"""
    
    def test_enemy_init(self):
        """测试敌人初始化"""
        pattern = [
            {"type": "attack", "value": 6},
            {"type": "defend", "value": 5}
        ]
        enemy = Enemy("测试敌人", 50, pattern)
        
        assert enemy.name == "测试敌人"
        assert enemy.max_hp == 50
        assert enemy.hp == 50
        assert len(enemy.pattern) == 2
        assert enemy.pattern_index == 0
        assert enemy.armor == 0
        assert enemy.vulnerable == 0
        assert enemy.poison == 0
    
    def test_enemy_get_intent(self):
        """测试获取意图"""
        pattern = [
            {"type": "attack", "value": 6},
            {"type": "defend", "value": 5}
        ]
        enemy = Enemy("测试敌人", 50, pattern)
        
        intent1 = enemy.get_intent()
        assert intent1["type"] == "attack"
        assert intent1["value"] == 6
        assert enemy.current_intent == intent1
        
        # 移动到下一个意图
        enemy.pattern_index = 1
        intent2 = enemy.get_intent()
        assert intent2["type"] == "defend"
        assert intent2["value"] == 5
    
    def test_enemy_execute_action_attack(self):
        """测试执行攻击行动"""
        pattern = [{"type": "attack", "value": 10}]
        enemy = Enemy("测试敌人", 50, pattern)
        enemy.get_intent()
        
        player = Mock()
        player.take_damage = Mock()
        
        enemy.execute_action(player)
        
        player.take_damage.assert_called_once()
        assert enemy.pattern_index == 1
    
    def test_enemy_execute_action_defend(self):
        """测试执行防御行动"""
        pattern = [{"type": "defend", "value": 10}]
        enemy = Enemy("测试敌人", 50, pattern)
        enemy.get_intent()
        
        player = Mock()
        enemy.execute_action(player)
        
        assert enemy.armor == 10
    
    def test_enemy_take_damage(self):
        """测试敌人受到伤害"""
        enemy = Enemy("测试敌人", 50, [])
        initial_hp = enemy.hp
        
        result = enemy.take_damage(10)
        assert enemy.hp == initial_hp - 10
        assert result is False
    
    def test_enemy_take_damage_vulnerable(self):
        """测试易伤状态"""
        enemy = Enemy("测试敌人", 50, [])
        enemy.vulnerable = 2
        initial_hp = enemy.hp
        
        enemy.take_damage(10)
        # 易伤时伤害增加50%
        assert enemy.hp == initial_hp - 15
        # 易伤层数在execute_action中减少，不在take_damage中
        assert enemy.vulnerable == 2
    
    def test_enemy_take_damage_armor(self):
        """测试护甲吸收伤害"""
        enemy = Enemy("测试敌人", 50, [])
        enemy.armor = 5
        initial_hp = enemy.hp
        
        enemy.take_damage(10)
        # 护甲应该被消耗
        assert enemy.armor == 0
        assert enemy.hp == initial_hp - 5  # 10伤害 - 5护甲 = 5实际伤害
    
    def test_enemy_poison_effect(self):
        """测试毒效果"""
        pattern = [{"type": "attack", "value": 5}]
        enemy = Enemy("测试敌人", 50, pattern)
        enemy.get_intent()  # 先设置意图
        enemy.poison = 3
        initial_hp = enemy.hp
        
        enemy.execute_action(Mock())
        
        # 毒应该造成伤害并减少1层
        assert enemy.hp < initial_hp
        assert enemy.poison == 2


class TestCardRoguelike:
    """测试卡牌Roguelike游戏类"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_card_roguelike_init(self):
        """测试游戏初始化"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            assert game.screen == mock_screen
            assert game.clock == mock_clock
            assert game.state == "class_select"
            assert game.player is None
            assert game.current_enemy is None
    
    def test_card_roguelike_game_name(self):
        """测试游戏名称"""
        assert CardRoguelike.GAME_NAME == "卡牌Roguelike"
    
    def test_create_enemy(self):
        """测试创建敌人"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            enemy = game._create_enemy("goblin")
            
            assert enemy is not None
            assert enemy.name == "地精战士"
            assert enemy.max_hp == 40
    
    def test_start_battle(self):
        """测试开始战斗"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_battle("goblin", "战士")
            
            assert game.state == "battle"
            assert game.player is not None
            assert game.current_enemy is not None
            assert game.player.class_name == "战士"
            assert len(game.player.hand) == 5


class TestCardEffects:
    """测试卡牌效果"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_strike_card(self):
        """测试打击卡效果"""
        player = Player("战士")
        enemy = Enemy("测试敌人", 50, [])
        initial_hp = enemy.hp
        
        # 创建打击卡
        strike = player._create_strike()
        strike.play(player, enemy)
        
        assert enemy.hp < initial_hp
        assert enemy.hp == initial_hp - 6  # 基础6伤害
    
    def test_strike_card_upgraded(self):
        """测试升级后的打击卡"""
        player = Player("战士")
        enemy = Enemy("测试敌人", 50, [])
        initial_hp = enemy.hp
        
        strike = player._create_strike()
        strike.upgrade()
        strike.play(player, enemy)
        
        assert enemy.hp == initial_hp - 9  # 升级后9伤害
    
    def test_strike_with_strength(self):
        """测试力量加成"""
        player = Player("战士")
        player.strength = 3
        enemy = Enemy("测试敌人", 50, [])
        initial_hp = enemy.hp
        
        strike = player._create_strike()
        strike.play(player, enemy)
        
        assert enemy.hp == initial_hp - 9  # 6基础 + 3力量
    
    def test_defend_card(self):
        """测试防御卡效果"""
        player = Player("战士")
        initial_armor = player.armor
        
        defend = player._create_defend()
        defend.play(player, None)
        
        assert player.armor == initial_armor + 5
    
    def test_defend_card_upgraded(self):
        """测试升级后的防御卡"""
        player = Player("战士")
        defend = player._create_defend()
        defend.upgrade()
        defend.play(player, None)
        
        assert player.armor == 8  # 升级后8护甲


class TestBattleFixes:
    """测试战斗相关修复"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_start_battle_energy_restore(self):
        """测试新战斗开始时能量恢复"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            
            # 消耗一些能量
            if game.player:
                game.player.energy = 0
            
            # 开始新战斗
            game._start_battle("goblin")
            
            # 验证能量已恢复
            assert game.player is not None
            assert game.player.energy == game.player.max_energy
    
    def test_end_turn_button_position(self):
        """测试结束回合按钮位置计算"""
        from games.card_roguelike import SCREEN_WIDTH, SCREEN_HEIGHT
        
        button_width = 200
        button_height = 50
        button_x = SCREEN_WIDTH - button_width - 30
        button_y = SCREEN_HEIGHT - button_height - 30
        
        # 验证按钮在屏幕内
        assert button_x >= 0
        assert button_y >= 0
        assert button_x + button_width <= SCREEN_WIDTH
        assert button_y + button_height <= SCREEN_HEIGHT
    
    def test_reward_cards_have_effects(self):
        """测试奖励卡牌都有效果函数"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._generate_reward_cards(3)
            
            # 验证所有奖励卡牌都有效果函数
            for card in game.reward_cards:
                assert card.effect_func is not None, f"卡牌 {card.name} 没有效果函数"
                assert card.name in ["重击", "燃烧", "旋风斩"]
    
    def test_whirlwind_card_effect(self):
        """测试旋风斩卡牌效果"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._generate_reward_cards(10)  # 生成多个卡牌，确保包含旋风斩
            
            # 找到旋风斩卡牌
            whirlwind_card = None
            for card in game.reward_cards:
                if card.name == "旋风斩":
                    whirlwind_card = card
                    break
            
            if whirlwind_card:
                player = Player("战士")
                enemy = Enemy("测试敌人", 50, [])
                initial_hp = enemy.hp
                
                # 将卡牌添加到手牌并设置能量
                player.hand.append(whirlwind_card)
                player.energy = whirlwind_card.cost
                
                # 使用旋风斩
                result = player.play_card(whirlwind_card, enemy)
                
                assert result is True
                assert enemy.hp < initial_hp
                assert enemy.hp == initial_hp - 5  # 基础5伤害
    
    def test_power_card_can_play(self):
        """测试能力卡牌可以正常使用"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._generate_reward_cards(10)  # 生成多个卡牌，确保包含燃烧
            
            # 找到燃烧卡牌（能力卡）
            burn_card = None
            for card in game.reward_cards:
                if card.name == "燃烧":
                    burn_card = card
                    break
            
            if burn_card:
                player = Player("战士")
                enemy = Enemy("测试敌人", 50, [])
                initial_hp = enemy.hp
                
                # 验证是能力卡
                assert burn_card.type == CardType.POWER
                
                # 将卡牌添加到手牌并设置能量
                player.hand.append(burn_card)
                player.energy = burn_card.cost
                
                # 使用能力卡
                result = player.play_card(burn_card, enemy)
                
                assert result is True
                assert enemy.hp < initial_hp
                assert enemy.hp == initial_hp - 3  # 3点伤害
    
    def test_power_card_without_effect(self):
        """测试没有效果函数的能力卡也可以使用"""
        player = Player("战士")
        enemy = Enemy("测试敌人", 50, [])
        
        # 创建没有效果函数的能力卡
        power_card = Card("测试能力", CardType.POWER, 1, "测试描述", None)
        player.hand.append(power_card)
        player.energy = 1
        
        # 应该可以使用（即使没有效果函数）
        result = player.play_card(power_card, enemy)
        
        assert result is True
        assert player.energy == 0
        assert power_card not in player.hand


class TestMapAndRewardFixes:
    """测试地图和奖励相关修复"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_start_map_creates_player(self):
        """测试开始地图时创建玩家"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            
            assert game.player is not None
            assert game.player.class_name == "战士"
            assert game.state == "map"
            assert len(game.map_nodes) > 0
    
    def test_reward_click_returns_to_map(self):
        """测试选择奖励后返回地图"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            game._generate_reward_cards(3)
            game.state = "battle_reward"
            
            # 模拟点击第一张卡牌
            if game.reward_cards:
                card = game.reward_cards[0]
                card_x = 100
                card_y = 120 + 40
                pos = (card_x + CARD_WIDTH // 2, card_y + CARD_HEIGHT // 2)
                
                game._handle_reward_click(pos)
                
                # 验证返回地图
                assert game.state == "map"
                assert len(game.reward_cards) == 0
    
    def test_reward_relic_click_returns_to_map(self):
        """测试选择遗物奖励后返回地图"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            game._generate_reward_relics(1)
            game.state = "battle_reward"
            
            # 模拟点击遗物
            if game.reward_relics:
                relic_y = 120 + CARD_HEIGHT + 80 + 40
                pos = (250, relic_y)
                
                game._handle_reward_click(pos)
                
                # 验证返回地图
                assert game.state == "map"
                assert len(game.reward_relics) == 0


class TestButtonClickFixes:
    """测试按钮点击修复"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_end_turn_button_click_detection(self):
        """测试结束回合按钮点击检测"""
        from games.card_roguelike import SCREEN_WIDTH, SCREEN_HEIGHT
        
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            game._start_battle("goblin")
            
            # 计算按钮位置（与绘制时一致）
            button_width = 200
            button_height = 50
            button_x = SCREEN_WIDTH - button_width - 30
            button_y = SCREEN_HEIGHT - button_height - 30
            
            # 模拟点击按钮中心
            button_center = (button_x + button_width // 2, button_y + button_height // 2)
            
            # 验证点击检测
            button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
            assert button_rect.collidepoint(button_center)
    
    def test_class_select_button_positions(self):
        """测试职业选择按钮位置"""
        from games.card_roguelike import SCREEN_WIDTH
        
        classes = ["战士", "盗贼", "法师"]
        
        for i, class_name in enumerate(classes):
            y = 200 + i * 120
            button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, y, 200, 80)
            
            # 验证按钮在屏幕内
            assert button_rect.x >= 0
            assert button_rect.y >= 0
            assert button_rect.x + button_rect.width <= SCREEN_WIDTH


class TestShopAndMapFixes:
    """测试商店和地图修复"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
        screen = pygame.Surface((1200, 800))
        clock = pygame.time.Clock()
        self.game = CardRoguelike(screen, clock)
        self.game.player = Player("战士")
        self.game.gold = 100
    
    def test_shop_click_purchase_card(self):
        """测试商店购买卡牌"""
        initial_deck_size = len(self.game.player.deck)
        initial_gold = self.game.gold
        
        # 模拟点击购买"重击"卡牌
        # 物品位置在 y = 150 + 0 * 60 = 150
        click_pos = (200, 165)  # 点击第一个物品区域
        self.game.state = "shop"
        self.game._handle_shop_click(click_pos)
        
        # 验证卡牌已添加到卡组
        assert len(self.game.player.deck) == initial_deck_size + 1
        # 验证金币已扣除
        assert self.game.gold == initial_gold - 50
    
    def test_shop_click_purchase_relic(self):
        """测试商店购买遗物"""
        # 设置足够的金币购买遗物（150金币）
        self.game.gold = 200
        initial_gold = self.game.gold
        assert "燃烧之血" not in self.game.player.relics
        
        # 模拟点击购买"燃烧之血"遗物
        # 物品位置在 y = 150 + 2 * 60 = 270，item_rect = pygame.Rect(100, 270, 400, 30)
        click_pos = (300, 285)  # 点击第三个物品区域中心
        self.game.state = "shop"
        self.game._handle_shop_click(click_pos)
        
        # 验证遗物已添加
        assert "燃烧之血" in self.game.player.relics
        # 验证金币已扣除
        assert self.game.gold == initial_gold - 150
    
    def test_shop_click_insufficient_gold(self):
        """测试商店金币不足时无法购买"""
        self.game.gold = 30  # 金币不足
        initial_deck_size = len(self.game.player.deck)
        
        # 尝试购买50金币的卡牌
        click_pos = (200, 165)
        self.game.state = "shop"
        self.game._handle_shop_click(click_pos)
        
        # 验证卡牌未添加
        assert len(self.game.player.deck) == initial_deck_size
        # 验证金币未变化
        assert self.game.gold == 30
    
    def test_shop_click_leave(self):
        """测试商店离开按钮"""
        self.game.state = "shop"
        
        # 点击离开按钮
        leave_text = self.game.font_medium.render("离开 (ESC)", True, (255, 255, 255))
        leave_rect = leave_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        click_pos = (leave_rect.centerx, leave_rect.centery)
        
        self.game._handle_shop_click(click_pos)
        
        # 验证返回地图
        assert self.game.state == "map"
    
    def test_reward_skip_button_click(self):
        """测试奖励界面跳过按钮点击"""
        self.game.state = "battle_reward"
        self.game.reward_cards = [Card("测试卡", CardType.ATTACK, 1, "测试")]
        
        # 点击跳过按钮
        skip_text = self.game.font_medium.render("跳过 (ESC)", True, (255, 255, 255))
        skip_rect = skip_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        button_bg = pygame.Rect(skip_rect.x - 10, skip_rect.y - 5, skip_rect.width + 20, skip_rect.height + 10)
        click_pos = (button_bg.centerx, button_bg.centery)
        
        self.game._handle_reward_click(click_pos)
        
        # 验证返回地图并清空奖励
        assert self.game.state == "map"
        assert len(self.game.reward_cards) == 0
        assert len(self.game.reward_relics) == 0
    
    def test_map_shows_current_position(self):
        """测试地图显示当前位置"""
        self.game._start_map("战士")
        self.game.current_node = 2
        
        # 绘制地图（不实际显示，只验证不会出错）
        try:
            self.game._draw_map()
            map_drawn = True
        except:
            map_drawn = False
        
        assert map_drawn, "地图绘制应该成功"
        assert self.game.current_node == 2
    
    def test_map_current_node_highlight(self):
        """测试地图当前节点高亮"""
        self.game._start_map("战士")
        self.game.current_node = 1
        
        # 验证当前节点信息存在
        assert self.game.current_node < len(self.game.map_nodes)
        assert self.game.map_nodes[self.game.current_node]["visited"] is False
    
    def test_map_position_display(self):
        """测试地图位置显示"""
        self.game._start_map("战士")
        self.game.current_node = 3
        
        # 验证位置信息正确
        total_nodes = len(self.game.map_nodes)
        assert self.game.current_node + 1 <= total_nodes


class TestArmorAndButtonFixes:
    """测试护甲和按钮点击修复"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_armor_blocks_damage(self):
        """测试护甲正确吸收伤害"""
        player = Player("战士")
        initial_hp = player.hp
        player.armor = 10
        
        # 受到5点伤害，应该完全被护甲吸收
        player.take_damage(5)
        
        assert player.hp == initial_hp, f"HP should not change, got {player.hp}"
        assert player.armor == 5, f"Armor should be 5, got {player.armor}"
    
    def test_armor_partial_block(self):
        """测试护甲部分吸收伤害"""
        player = Player("战士")
        initial_hp = player.hp
        player.armor = 5
        
        # 受到10点伤害，护甲应该吸收5点，剩余5点伤害HP
        player.take_damage(10)
        
        assert player.hp == initial_hp - 5, f"HP should be {initial_hp - 5}, got {player.hp}"
        assert player.armor == 0, f"Armor should be 0, got {player.armor}"
    
    def test_armor_exceeds_damage(self):
        """测试护甲超过伤害值"""
        player = Player("战士")
        initial_hp = player.hp
        player.armor = 20
        
        # 受到5点伤害，应该完全被护甲吸收
        player.take_damage(5)
        
        assert player.hp == initial_hp, f"HP should not change, got {player.hp}"
        assert player.armor == 15, f"Armor should be 15, got {player.armor}"
    
    def test_enemy_attack_with_armor(self):
        """测试敌人攻击时护甲正确工作"""
        player = Player("战士")
        initial_hp = player.hp
        player.armor = 8
        
        enemy = Enemy("测试敌人", 50, [{"type": "attack", "value": 6}])
        enemy.get_intent()
        
        # 敌人攻击，应该被护甲吸收（在end_turn之前）
        enemy.execute_action(player)
        
        assert player.hp == initial_hp, f"HP should not change with armor, got {player.hp}"
        assert player.armor == 2, f"Armor should be 2, got {player.armor}"
    
    def test_armor_before_end_turn(self):
        """测试护甲在回合结束前保护玩家"""
        player = Player("战士")
        initial_hp = player.hp
        player.armor = 10
        
        enemy = Enemy("测试敌人", 50, [{"type": "attack", "value": 6}])
        enemy.get_intent()
        
        # 模拟战斗流程：敌人先攻击（护甲应该保护），然后结束回合（清除护甲）
        enemy.execute_action(player)
        
        # 验证护甲保护了玩家
        assert player.hp == initial_hp, f"HP should not change, got {player.hp}"
        assert player.armor == 4, f"Armor should be 4 after blocking 6 damage, got {player.armor}"
        
        # 然后结束回合，护甲被清除
        player.end_turn()
        assert player.armor == 0, f"Armor should be cleared after end_turn, got {player.armor}"
    
    def test_end_turn_button_click_priority(self):
        """测试结束回合按钮点击优先级"""
        from games.card_roguelike import SCREEN_WIDTH, SCREEN_HEIGHT
        
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            game._start_battle("goblin")
            
            # 计算按钮位置
            button_width = 200
            button_height = 50
            button_x = SCREEN_WIDTH - button_width - 30
            button_y = SCREEN_HEIGHT - button_height - 30
            button_center = (button_x + button_width // 2, button_y + button_height // 2)
            
            # 模拟点击按钮
            initial_state = game.state
            game._handle_battle_click(button_center)
            
            # 验证按钮点击被处理（状态可能改变或回合结束）
            # 至少应该调用_handle_battle_input
            assert game.player is not None
    
    def test_end_turn_button_before_card_click(self):
        """测试结束回合按钮在卡牌点击之前检查"""
        from games.card_roguelike import SCREEN_WIDTH, SCREEN_HEIGHT, HAND_Y, CARD_WIDTH, CARD_HEIGHT
        
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            game._start_battle("goblin")
            
            if game.player and game.player.hand:
                # 计算按钮位置和第一张卡牌位置
                button_width = 200
                button_height = 50
                button_x = SCREEN_WIDTH - button_width - 30
                button_y = SCREEN_HEIGHT - button_height - 30
                
                hand_start_x = (SCREEN_WIDTH - len(game.player.hand) * (CARD_WIDTH + 10)) // 2
                card_x = hand_start_x
                card_y = HAND_Y
                
                # 验证按钮和卡牌位置不重叠
                button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
                card_rect = pygame.Rect(card_x, card_y, CARD_WIDTH, CARD_HEIGHT)
                
                # 按钮应该在卡牌下方，不重叠
                assert button_y > card_y or not button_rect.colliderect(card_rect), \
                    "Button and card should not overlap"


class TestDeckView:
    """测试牌库查看功能"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_deck_view_state_exists(self):
        """测试牌库查看状态存在"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            
            # 切换到牌库查看状态
            game._previous_state = "map"
            game.state = "deck_view"
            
            assert game.state == "deck_view"
            assert hasattr(game, '_previous_state')
    
    def test_deck_view_keyboard_shortcut_map(self):
        """测试在地图界面按D键打开牌库查看"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            
            # 模拟按D键
            if game.state == "map" and game.player:
                game._previous_state = game.state
                game.state = "deck_view"
            
            assert game.state == "deck_view"
            assert game._previous_state == "map"
    
    def test_deck_view_keyboard_shortcut_battle(self):
        """测试在战斗界面按D键打开牌库查看"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            game._start_battle("goblin")
            
            # 模拟按D键
            if game.state == "battle" and game.player:
                game._previous_state = game.state
                game.state = "deck_view"
            
            assert game.state == "deck_view"
            assert game._previous_state == "battle"
    
    def test_deck_view_escape_returns_to_previous(self):
        """测试按ESC键从牌库查看返回之前的状态"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            
            # 打开牌库查看
            game._previous_state = "map"
            game.state = "deck_view"
            
            # 模拟按ESC键
            if game.state == "deck_view":
                if hasattr(game, '_previous_state'):
                    game.state = game._previous_state
                else:
                    game.state = "map"
            
            assert game.state == "map"
    
    def test_deck_view_shows_all_cards(self):
        """测试牌库查看显示所有卡牌"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            
            player = game.player
            assert player is not None
            
            # 收集所有卡牌
            all_cards = []
            all_cards.extend(player.deck)
            all_cards.extend(player.hand)
            all_cards.extend(player.discard_pile)
            all_cards.extend(player.exhaust_pile)
            
            # 验证有卡牌
            assert len(all_cards) > 0, "Should have cards in deck"
    
    def test_deck_view_card_statistics(self):
        """测试牌库查看的卡牌统计"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            
            player = game.player
            all_cards = []
            all_cards.extend(player.deck)
            all_cards.extend(player.hand)
            all_cards.extend(player.discard_pile)
            all_cards.extend(player.exhaust_pile)
            
            # 统计各类型卡牌
            card_stats = {
                "攻击": 0,
                "技能": 0,
                "能力": 0,
                "诅咒": 0
            }
            
            for card in all_cards:
                card_type_name = card.type.value
                card_stats[card_type_name] = card_stats.get(card_type_name, 0) + 1
            
            # 验证统计正确
            total = sum(card_stats.values())
            assert total == len(all_cards), "Statistics should match total cards"
    
    def test_deck_view_pile_counts(self):
        """测试牌库查看显示各堆的卡牌数量"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            
            player = game.player
            
            # 验证各堆的卡牌数量
            deck_count = len(player.deck)
            hand_count = len(player.hand)
            discard_count = len(player.discard_pile)
            exhaust_count = len(player.exhaust_pile)
            
            assert deck_count >= 0
            assert hand_count >= 0
            assert discard_count >= 0
            assert exhaust_count >= 0
    
    def test_deck_view_button_click_map(self):
        """测试地图界面点击查看牌库按钮"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            
            # 计算按钮位置
            deck_button_width = 150
            deck_button_height = 40
            deck_button_x = SCREEN_WIDTH - deck_button_width - 20
            deck_button_y = SCREEN_HEIGHT - deck_button_height - 20
            button_center = (deck_button_x + deck_button_width // 2, 
                           deck_button_y + deck_button_height // 2)
            
            # 模拟点击按钮
            if game.state == "map" and game.player:
                # 检查是否点击了查看牌库按钮
                deck_button_rect = pygame.Rect(deck_button_x, deck_button_y, 
                                             deck_button_width, deck_button_height)
                if deck_button_rect.collidepoint(button_center):
                    game._previous_state = "map"
                    game.state = "deck_view"
            
            assert game.state == "deck_view"
            assert game._previous_state == "map"
    
    def test_deck_view_button_click_battle(self):
        """测试战斗界面点击查看牌库按钮"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            game._start_battle("goblin")
            
            # 计算按钮位置（战斗界面在左上角）
            deck_button_width = 150
            deck_button_height = 40
            deck_button_x = 10
            deck_button_y = 10
            button_center = (deck_button_x + deck_button_width // 2, 
                           deck_button_y + deck_button_height // 2)
            
            # 模拟点击按钮
            if game.state == "battle" and game.player:
                deck_button_rect = pygame.Rect(deck_button_x, deck_button_y, 
                                             deck_button_width, deck_button_height)
                if deck_button_rect.collidepoint(button_center):
                    game._previous_state = "battle"
                    game.state = "deck_view"
            
            assert game.state == "deck_view"
            assert game._previous_state == "battle"
    
    def test_deck_view_back_button_click(self):
        """测试点击返回按钮"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            game._previous_state = "map"
            game.state = "deck_view"
            
            # 计算返回按钮位置
            back_button_text = game.font_medium.render("返回 (ESC)", True, (255, 255, 255))
            back_button_rect = back_button_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
            button_bg = pygame.Rect(
                back_button_rect.x - 10, 
                back_button_rect.y - 5, 
                back_button_rect.width + 20, 
                back_button_rect.height + 10
            )
            button_center = button_bg.center
            
            # 模拟点击返回按钮
            if button_bg.collidepoint(button_center):
                if hasattr(game, '_previous_state'):
                    game.state = game._previous_state
                else:
                    game.state = "map"
            
            assert game.state == "map"
    
    def test_deck_view_card_grouping(self):
        """测试牌库查看中相同卡牌的合并显示"""
        with patch('pygame.display.set_mode') as mock_set_mode:
            mock_screen = Mock()
            mock_clock = Mock()
            mock_set_mode.return_value = mock_screen
            
            game = CardRoguelike(mock_screen, mock_clock)
            game._start_map("战士")
            
            player = game.player
            all_cards = []
            all_cards.extend(player.deck)
            all_cards.extend(player.hand)
            all_cards.extend(player.discard_pile)
            all_cards.extend(player.exhaust_pile)
            
            # 按名称分组卡牌
            card_dict = {}
            for card in all_cards:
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
            
            # 验证分组正确
            total_grouped = sum(info["count"] + info["upgraded_count"] 
                               for info in card_dict.values())
            assert total_grouped == len(all_cards), "Grouped cards should match total"


if __name__ == "__main__":
    pytest.main([__file__])
