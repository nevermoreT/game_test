# 多游戏平台 (Multi-Game Platform)

基于 Python/Pygame 的插件式多游戏平台，支持动态加载和管理多个游戏。

## 功能特性

- 🎮 **游戏中心首页**：动态展示所有可用游戏
- 🔌 **插件式架构**：每个游戏都是独立模块，易于扩展
- 🎯 **无缝切换**：支持游戏启动、暂停和返回首页
- 🐍 **内置游戏**：贪吃蛇游戏（Snake）、坦克大战（Tank Battle）、卡牌Roguelike（Card Roguelike）
- 📖 **详细文档**：查看 [CARD_ROGUELIKE.md](CARD_ROGUELIKE.md) 了解卡牌Roguelike游戏完整说明

## 项目结构

```
game_test/
├── main.py              # 主程序入口
├── game_center.py       # 游戏中心核心模块
├── games/               # 游戏插件目录
│   ├── __init__.py
│   ├── snake.py         # 贪吃蛇游戏
│   ├── tank_battle.py    # 坦克大战游戏
│   └── card_roguelike.py # 卡牌Roguelike游戏
├── requirements.txt     # 依赖包
├── requirements-dev.txt # 开发依赖（测试工具等）
├── pytest.ini          # pytest 配置
├── tests/              # 测试目录
│   ├── test_font_utils.py
│   ├── test_game_center.py
│   ├── test_snake.py
│   └── test_tank_battle.py
├── .github/
│   └── workflows/
│       └── ci.yml      # GitHub Actions CI 配置
└── README.md           # 项目说明
```

## 安装与运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行程序

```bash
python main.py
```

### 3. 运行测试

```bash
# 安装测试依赖
pip install -r requirements-dev.txt

# 运行所有测试
pytest tests/ -v

# 运行测试并生成覆盖率报告
pytest tests/ -v --cov=. --cov-report=html

# 查看覆盖率报告
# 打开 htmlcov/index.html
```

## 使用说明

### 游戏中心

- 启动程序后，会显示游戏中心首页
- 点击游戏按钮即可启动对应游戏
- 在游戏中按 `ESC` 键返回游戏中心

### 贪吃蛇游戏

- **方向控制**：使用方向键（↑↓←→）控制蛇的移动
- **暂停**：按空格键暂停/继续游戏
- **重新开始**：游戏结束后按 `R` 键重新开始
- **返回菜单**：按 `ESC` 键返回游戏中心

### 坦克大战游戏

- **移动控制**：使用 WASD 或方向键（↑↓←→）控制坦克移动
- **射击**：按空格键发射子弹
- **暂停**：按 `P` 键暂停/继续游戏
- **游戏目标**：消灭所有敌人，每波敌人数量会逐渐增加
- **生命系统**：玩家有 3 点生命值，被敌人子弹击中会减少生命
- **重新开始**：游戏结束后按 `R` 键重新开始
- **返回菜单**：按 `ESC` 键返回游戏中心

### 卡牌Roguelike游戏

- **游戏类型**：回合制卡牌策略 Roguelike
- **职业选择**：战士、盗贼、法师三种职业
- **战斗系统**：回合制卡牌战斗，策略性强
- **地图探索**：随机地图节点，包含战斗、休息、商店、首领
- **成长系统**：收集卡牌、遗物，升级卡牌
- **操作说明**：
  - 鼠标左键：使用卡牌、点击按钮
  - 空格键：结束回合
  - ESC键：返回游戏中心
- **详细文档**：查看 [CARD_ROGUELIKE.md](CARD_ROGUELIKE.md) 获取完整游戏指南

## 添加新游戏

要添加新游戏，只需在 `games/` 目录下创建新的 Python 文件，并遵循以下规范：

### 1. 创建游戏类

```python
from game_center import BaseGame

class YourGame(BaseGame):
    GAME_NAME = "你的游戏名称"  # 在菜单中显示的名称
    
    def __init__(self, screen, clock):
        super().__init__(screen, clock)
        # 初始化你的游戏
    
    def run(self):
        # 实现游戏主循环
        while self.running:
            result = self.handle_events()
            if result == 'quit':
                return 'quit'
            # 你的游戏逻辑
            pygame.display.flip()
            self.clock.tick(60)
        return None
```

### 2. 游戏类要求

- 必须继承 `BaseGame` 类
- 必须设置 `GAME_NAME` 属性（游戏显示名称）
- 必须实现 `run()` 方法（游戏主循环）
- 使用 `self.screen` 进行绘制
- 使用 `self.clock` 控制帧率
- 返回 `'quit'` 或 `None` 表示游戏结束

### 3. 示例

参考 `games/snake.py` 的实现方式。

## 技术架构

### 核心模块

- **main.py**：程序入口，初始化并运行游戏中心
- **game_center.py**：游戏中心核心逻辑
  - `GameCenter`：主类，管理游戏注册和界面
  - `BaseGame`：游戏基类，所有游戏都应继承此类

### 插件系统

- 自动扫描 `games/` 目录下的 Python 文件
- 动态导入并注册继承自 `BaseGame` 的游戏类
- 无需修改核心代码即可添加新游戏

## 测试与 CI/CD

### 单元测试

项目使用 pytest 进行单元测试，覆盖核心功能：

- 字体工具模块测试
- 游戏中心模块测试
- 贪吃蛇游戏测试
- 坦克大战游戏测试（包括蓄力系统、伤害系统等）

### 运行测试

```bash
# 安装测试依赖
pip install -r requirements-dev.txt

# 运行所有测试
pytest tests/ -v

# 运行测试并查看覆盖率
pytest tests/ -v --cov=. --cov-report=term

# 生成 HTML 覆盖率报告
pytest tests/ -v --cov=. --cov-report=html
# 然后打开 htmlcov/index.html 查看报告
```

### GitHub Actions CI

项目配置了 GitHub Actions 持续集成，在以下情况自动运行：

- Push 到 `main`/`master`/`develop` 分支
- 创建 Pull Request

CI 会在多个环境运行测试：
- **操作系统**：Ubuntu, Windows, macOS
- **Python 版本**：3.9, 3.10, 3.11, 3.12

CI 工作流包括：
- 运行单元测试
- 代码覆盖率检查
- 代码风格检查（flake8）

查看 CI 配置：`.github/workflows/ci.yml`

## 开发计划

- [x] 游戏中心首页
- [x] 插件式游戏系统
- [x] 贪吃蛇游戏
- [x] 坦克大战游戏
- [x] 卡牌Roguelike游戏（基础版本）
- [x] 单元测试和 CI/CD
- [ ] 更多游戏（俄罗斯方块、打砖块等）
- [ ] 游戏存档功能
- [ ] 设置界面

## 许可证

MIT License
