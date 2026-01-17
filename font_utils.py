"""
字体工具模块
用于查找和加载支持中文的系统字体
"""
import pygame
import os
import sys


def get_chinese_font(size: int):
    """
    获取支持中文的字体
    
    Args:
        size: 字体大小
    
    Returns:
        pygame.font.Font 对象
    """
    # Windows 系统常见中文字体列表（按优先级排序）
    chinese_fonts = [
        'Microsoft YaHei',      # 微软雅黑
        'SimHei',               # 黑体
        'SimSun',               # 宋体
        'KaiTi',                # 楷体
        'FangSong',             # 仿宋
        'Microsoft JhengHei',   # 微软正黑体（繁体）
        'PMingLiU',             # 新细明体（繁体）
    ]
    
    # 尝试使用系统字体
    for font_name in chinese_fonts:
        try:
            font = pygame.font.SysFont(font_name, size)
            # 测试字体是否能正确渲染中文
            test_surface = font.render('测试', True, (255, 255, 255))
            if test_surface.get_width() > 0:
                return font
        except:
            continue
    
    # 如果系统字体都不可用，尝试使用默认字体
    try:
        return pygame.font.Font(None, size)
    except:
        # 最后的备选方案：使用系统默认字体
        try:
            return pygame.font.SysFont(None, size)
        except:
            return pygame.font.Font(None, size)


def init_console_encoding():
    """初始化控制台编码为 UTF-8"""
    if sys.platform == 'win32':
        try:
            # 设置标准输出编码为 UTF-8
            if hasattr(sys.stdout, 'reconfigure'):
                sys.stdout.reconfigure(encoding='utf-8')
            if hasattr(sys.stderr, 'reconfigure'):
                sys.stderr.reconfigure(encoding='utf-8')
        except:
            pass
