# 贡献指南

感谢您对项目的关注！本文档将帮助您了解如何为项目做出贡献。

## 开发环境设置

1. **克隆仓库**
   ```bash
   git clone <repository-url>
   cd game_test
   ```

2. **安装依赖**
   ```bash
   # 安装运行依赖
   pip install -r requirements.txt
   
   # 安装开发依赖
   pip install -r requirements-dev.txt
   ```

3. **运行测试**
   ```bash
   pytest tests/ -v
   ```

## 代码规范

- 遵循 PEP 8 Python 代码风格
- 使用类型提示（Type Hints）
- 编写清晰的文档字符串（Docstrings）
- 保持函数简洁，单一职责

## 添加新游戏

1. 在 `games/` 目录下创建新的 Python 文件
2. 继承 `BaseGame` 类
3. 实现 `run()` 方法
4. 设置 `GAME_NAME` 属性
5. 添加相应的单元测试

## 提交代码

1. 创建功能分支
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. 提交更改
   ```bash
   git add .
   git commit -m "描述你的更改"
   ```

3. 推送并创建 Pull Request
   ```bash
   git push origin feature/your-feature-name
   ```

## 测试要求

- 所有新功能必须包含单元测试
- 测试覆盖率不应低于当前水平
- 确保所有测试通过后再提交

## 问题报告

如果发现 bug 或有功能建议，请创建 Issue 并详细描述。
