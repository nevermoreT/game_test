"""
多游戏平台 - 主程序入口
基于 Pygame 的游戏中心，支持插件式游戏模块
"""
import pygame
import sys
from font_utils import init_console_encoding
from game_center import GameCenter

# 初始化控制台编码
init_console_encoding()

def main():
    """主程序入口"""
    pygame.init()
    
    # 初始化游戏中心
    game_center = GameCenter()
    
    # 运行游戏中心
    game_center.run()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
