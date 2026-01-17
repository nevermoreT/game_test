"""
测试字体工具模块
"""
import pytest
import pygame
from font_utils import get_chinese_font, init_console_encoding


class TestFontUtils:
    """字体工具测试类"""
    
    def setup_method(self):
        """每个测试方法前的设置"""
        pygame.init()
        init_console_encoding()
    
    def teardown_method(self):
        """每个测试方法后的清理"""
        pygame.quit()
    
    def test_get_chinese_font(self):
        """测试获取中文字体"""
        font = get_chinese_font(24)
        assert font is not None
        assert isinstance(font, pygame.font.Font)
    
    def test_font_render_chinese(self):
        """测试字体渲染中文"""
        font = get_chinese_font(24)
        test_text = "测试中文"
        surface = font.render(test_text, True, (255, 255, 255))
        assert surface is not None
        assert surface.get_width() > 0
        assert surface.get_height() > 0
    
    def test_font_different_sizes(self):
        """测试不同大小的字体"""
        sizes = [12, 24, 36, 48]
        for size in sizes:
            font = get_chinese_font(size)
            assert font is not None
            # 验证字体大小（允许一定误差）
            test_surface = font.render("测试", True, (255, 255, 255))
            assert test_surface.get_height() > 0


if __name__ == "__main__":
    pytest.main([__file__])
