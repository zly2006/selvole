# Telegram AI Code Assistant Bot

自动化AI代码修改助手，帮助非技术用户对 [zhihu-plus-plus](https://github.com/zly2006/zhihu-plus-plus) 项目进行自然语言驱动的代码修改。

## 🎯 功能

- **自然语言驱动**: 用户只需描述需求，AI自动分析并生成代码修改
- **自动化工作流**: 从需求验证到编译APK的完整自动化流程
- **实时进度通知**: 全程实时推送任务进度
- **APK直接交付**: 编译完成后直接上传APK给用户测试
- **项目隔离**: 每个用户独立的工作空间，互不影响

## 📋 系统要求

- Python 3.13+
- Git
- Android SDK (带 `gradle`)
- 网络连接（克隆项目、调用API）
- 磁盘空间（每个项目克隆 500MB+）

## 🚀 快速开始

### 1. 配置环境

```bash
cd /Users/zhaoliyan/PycharmProjects/selvole

# 安装依赖（使用uv）
uv sync

# 配置环境变量
cp .env.example .env
# 编辑 .env，设置你的 API tokens
```

### 2. 环境变量配置

编辑 `.env` 文件：

```env
# Telegram Bot
TELEGRAM_BOT_TOKEN=你的token

# Dashscope API (用于代码修改)
DASHSCOPE_API_URL=https://coding.dashscope.aliyuncs.com/apps/anthropic
DASHSCOPE_API_TOKEN=你的token
DASHSCOPE_MODEL=glm-5

# 项目路径
WORKSPACE_ROOT=./workspace
ANDROID_SDK_DIR=/Users/zhaoliyan/Library/Android/sdk

# 日志
LOG_LEVEL=INFO
```

### 3. 启动Bot

```bash
python3 main.py
```

你会看到类似的输出：
```
2026-03-01 09:30:00,000 - selvole - INFO - ============================================================
2026-03-01 09:30:00,100 - selvole - INFO - Telegram AI Code Assistant - Starting
2026-03-01 09:30:00,200 - selvole - INFO - ✅ Bot命令已注册
2026-03-01 09:30:00,300 - selvole - INFO - 🚀 开始轮询消息...
```

## 💬 使用指南

### 基本命令

```
/start - 查看欢迎信息和功能说明
/help - 查看帮助文档和常见问题
/aitask <你的需求> - 执行AI代码修改任务
```

### /aitask 命令使用

#### ✅ 好的需求描述（清楚、具体、≥50字）

```
/aitask 在应用的主设置页面添加一个深色模式的开关按钮。
用户可以点击这个开关来在深色模式和浅色模式之间切换。
深色模式应该使用深灰色（#1e1e1e）背景和浅色文本（#ffffff）。
该开关应该位于设置页面的顶部，并在应用重启后保持用户的选择。
```

#### ❌ 不好的需求描述

```
/aitask 添加深色模式
/aitask 改代码
/aitask 修改UI
```

### 工作流程

1. **需求验证** ✅
   - 检查需求长度（≥50字）
   - 检查内容完整性

2. **项目准备** 📥
   - 克隆或更新项目代码
   - 获取项目结构上下文

3. **代码生成** 🤖
   - 调用Dashscope API
   - 根据需求生成修改脚本

4. **脚本执行** 📝
   - 执行生成的修改脚本
   - 自动应用代码改动

5. **APK编译** 🔨
   - 使用Gradle编译Debug APK
   - 时间: 10-20分钟（首次较长）

6. **结果交付** 📤
   - 上传APK给用户
   - 提供测试说明

## 📂 项目结构

```
selvole/
├── main.py                 # 入口文件
├── bot.py                  # Telegram机器人主逻辑
├── config.py               # 配置管理
├── logger_config.py        # 日志配置
├── validator.py            # 输入验证
├── workspace_manager.py    # 工作空间和Git操作
├── code_executor.py        # Dashscope API集成和代码执行
├── build_manager.py        # Gradle编译系统
├── message_handler.py      # Telegram消息发送
├── .env                    # 环境变量（不提交到git）
└── workspace/              # 用户工作空间目录
    └── {username}/         # 每个用户的独立目录
        └── zhihu-plus-plus/  # 克隆的项目
```

## 🔧 核心模块说明

### `validator.py` - 输入验证
- 验证提示词长度（≥50字）
- 检查内容完整性

### `workspace_manager.py` - 工作空间管理
- `git clone` 项目
- `git pull` 更新项目
- 获取项目结构

### `code_executor.py` - 代码执行引擎
- 调用Dashscope API分析需求
- 生成修改脚本
- 在项目目录执行脚本

### `build_manager.py` - 构建系统
- 配置Android SDK环境
- 执行Gradle编译
- 解析编译错误

### `message_handler.py` - 消息处理
- 分片发送长消息（>4096字）
- 上传文件到Telegram
- 发送进度通知

## ⚠️ 常见问题

### Q: 编译时间太长？
A: 这是正常的。首次编译需要：
- 下载Gradle (~200MB)
- 下载Kotlin编译器
- 下载所有项目依赖
- 实际编译代码

总时间通常 10-20 分钟。后续编译会快得多。

### Q: 需求没有正确实现？
A: 常见原因：
1. 需求描述不够详细（提供更多上下文）
2. 修改与现有代码冲突（先执行其他任务）
3. API调用异常（检查网络和token）

**解决方案**: 重新提交更详细的需求描述

### Q: APK文件太大？
A: 这是正常的。Android应用通常：
- Debug APK: 30-100MB
- 包含资源、代码、依赖

如果>100MB，可能是：
- 生成了测试代码
- 包含了不必要的依赖
- 需要优化项目配置

### Q: 上传文件失败？
A: Telegram限制：
- 文件大小 < 2GB
- 超过会报错

**解决方案**: 
- 清理项目构建缓存
- 重新编译

## 🔒 安全考虑

⚠️ **重要**: 本项目会执行用户提示词生成的脚本，使用时需注意：

1. **代码审查**: AI生成的脚本可能有bug或安全风险
2. **隔离执行**: 每个用户独立工作空间，互不影响
3. **备份**: 生成脚本前，项目代码已由git管理
4. **限制**: 生成的脚本在项目目录运行，无法访问系统其他部分

## 📝 开发记录

- ✅ Telegram Bot框架
- ✅ 需求验证系统
- ✅ 工作空间管理
- ✅ Dashscope API集成
- ✅ Gradle编译系统
- ✅ 消息和文件发送
- ✅ 异步任务处理
- ✅ 错误处理和日志

## 🚀 未来计划

- [ ] 支持release构建
- [ ] 编译产物CDN托管
- [ ] 任务历史记录数据库
- [ ] 用户反馈系统
- [ ] 代码修改预览（diff显示）
- [ ] 并行任务队列
- [ ] Web仪表板

## 📧 支持

遇到问题？检查以下内容：

1. **日志输出** - 查看详细错误信息
2. **.env配置** - 确保所有token正确
3. **网络连接** - 检查API和git连接
4. **磁盘空间** - 确保有足够空间存储项目

## 📄 许可证

MIT License
