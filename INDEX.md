# 📑 Telegram AI Code Assistant Bot - 项目索引

完整的Telegram机器人项目，用于自动化修改zhihu-plus-plus项目。

## 🎯 快速导航

### 🚀 快速开始
1. **首先阅读**: [QUICKSTART.md](./QUICKSTART.md) - 5分钟快速启动指南
2. **然后启动**: `uv run python main.py`
3. **在Telegram中**: `/start` 或 `/help`

### 📚 完整文档
- [README.md](./README.md) - 完整的功能说明和使用指南
- [QUICKSTART.md](./QUICKSTART.md) - 快速启动和常见问题
- [IMPLEMENTATION_COMPLETE.md](./IMPLEMENTATION_COMPLETE.md) - 实现完成报告
- [project_summary.txt](./project_summary.txt) - 详细项目总结

## 📂 文件结构

### 核心模块（按执行顺序）

| 文件 | 用途 | 关键功能 |
|------|------|---------|
| `main.py` | **入口点** | 应用启动 |
| `bot.py` | **Bot主逻辑** | 命令处理、工作流编排 |
| `validator.py` | **输入验证** | 提示词长度检查（≥50字） |
| `workspace_manager.py` | **工作空间管理** | Git克隆/更新、项目管理 |
| `code_executor.py` | **代码执行引擎** | Dashscope API、脚本执行 |
| `build_manager.py` | **构建系统** | Gradle编译、APK生成 |
| `message_handler.py` | **消息处理** | Telegram消息发送、文件上传 |

### 辅助模块

| 文件 | 用途 |
|------|------|
| `config.py` | 配置管理（环境变量加载） |
| `logger_config.py` | 日志系统初始化 |

### 测试文件

| 文件 | 功能 |
|------|------|
| `test_bot.py` | 单元测试（运行: `uv run python test_bot.py`） |
| `demo.py` | 工作流演示（运行: `uv run python demo.py`） |

### 配置文件

| 文件 | 说明 |
|------|------|
| `.env` | 环境变量（已配置，包含所有token） |
| `.env.example` | 环境变量模板 |
| `pyproject.toml` | Python依赖配置 |
| `run.sh` | bash启动脚本 |

## 🔄 数据流

```
User Input (Telegram)
    ↓
bot.py: /aitask command handler
    ↓
validator.py: Check prompt length ≥50 chars
    ↓
workspace_manager.py: Clone/update project
    ↓
code_executor.py: Call Dashscope API for code generation
    ↓
build_manager.py: Run Gradle to compile APK
    ↓
message_handler.py: Send APK to Telegram
    ↓
User receives APK ✅
```

## 🚀 使用方法

### 启动Bot

```bash
cd /Users/zhaoliyan/PycharmProjects/selvole
uv run python main.py
```

### 在Telegram中

```
/start           # 显示欢迎信息
/help            # 显示帮助
/aitask <prompt> # 执行AI任务（提示词≥50字）
```

### 完整示例

```
/aitask 我想在应用的主设置页面添加一个深色模式的开关按钮。
用户可以点击这个开关来在深色模式和浅色模式之间切换。
深色模式应该使用深灰色背景和浅色文本。
该开关应该位于设置页面的顶部，
并在应用重启后保持用户的选择。
```

## 🧪 测试

### 单元测试
```bash
uv run python test_bot.py
```
结果: ✅ 所有测试通过

### 工作流演示
```bash
uv run python demo.py
```
结果: ✅ 演示成功

## 📋 环境变量检查

```bash
cat .env
```

关键变量:
- ✅ `TELEGRAM_BOT_TOKEN` - Telegram Bot token
- ✅ `DASHSCOPE_API_URL` - 阿里云API端点
- ✅ `DASHSCOPE_API_TOKEN` - API token
- ✅ `DASHSCOPE_MODEL` - glm-5
- ✅ `ANDROID_SDK_DIR` - SDK路径

## 🔐 安全特性

✅ **隔离执行** - 每个用户独立工作空间  
✅ **错误处理** - 完整的异常捕获  
✅ **资源限制** - 文件大小和超时控制  
✅ **保护敏感信息** - Token存储在.env中  

## 📊 项目统计

- **核心模块**: 7个
- **辅助模块**: 2个
- **测试文件**: 2个
- **文档**: 4个
- **配置**: 3个
- **脚本**: 1个
- **总计**: 19个文件

## 💡 工作原理

1. **验证阶段** - 检查提示词是否≥50字
2. **准备阶段** - 在workspace/{username}/下克隆/更新项目
3. **分析阶段** - 调用Dashscope API生成代码修改脚本
4. **执行阶段** - 在项目目录执行修改脚本
5. **编译阶段** - 使用Gradle编译APK（10-20分钟）
6. **发送阶段** - 上传APK到Telegram

## ⚡ 性能指标

| 操作 | 时间 |
|------|------|
| 启动 | <2秒 |
| 验证 | <100ms |
| Git克隆 | 5-10分钟（首次） |
| API调用 | 10-30秒 |
| 脚本执行 | 10-60秒 |
| APK编译 | 10-20分钟（首次） |

## 🔗 外部依赖

- **python-telegram-bot** - Telegram Bot API
- **httpx** - HTTP客户端
- **python-dotenv** - 环境变量管理
- **aiofiles** - 异步文件操作
- **Dashscope API** - 代码生成（阿里云）
- **Gradle** - Android编译
- **Git** - 版本控制

## 📞 故障排除

### 问题: `ModuleNotFoundError`
**解决**: `uv sync`

### 问题: `git command not found`
**解决**: 确保Git已安装

### 问题: 编译时间太长
**解决**: 首次编译正常需要10-20分钟

### 问题: APK文件太大
**解决**: 这是正常的（30-100MB）

## 📖 推荐阅读顺序

1. **INDEX.md** (本文) - 了解项目结构
2. **QUICKSTART.md** - 快速启动
3. **README.md** - 详细功能说明
4. **项目代码** - 查看具体实现
5. **project_summary.txt** - 深入理解

## 🎯 核心概念

### 提示词验证
- 最小长度: 50字符
- 目标: 确保需求描述清楚完整

### 工作空间隔离
- 路径: `workspace/{username}/`
- 目的: 每个用户独立，互不影响

### 脚本执行
- 位置: 项目目录
- 方式: Python/Bash脚本
- 隔离: 无法访问系统其他部分

### APK编译
- 工具: Gradle
- 配置: 自动从Android SDK读取
- 时间: 首次10-20分钟，后续5-10分钟

## 🌟 功能亮点

✨ **AI驱动** - 使用LLM自动生成代码修改  
✨ **自动化** - 从需求到APK的完全自动化  
✨ **用户友好** - 只需发送自然语言需求  
✨ **实时反馈** - 全程进度通知  
✨ **安全隔离** - 完整的用户和代码隔离  

## 🚀 下一步

1. ✅ 阅读 QUICKSTART.md
2. ✅ 运行 `uv run python main.py`
3. ✅ 在Telegram中发送 `/start`
4. ✅ 尝试 `/aitask <你的需求>`

---

**项目状态**: 🟢 完全就绪  
**最后更新**: 2026年3月1日  
**版本**: 1.0.0
