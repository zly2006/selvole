# 🚀 快速启动指南

## 1️⃣ 安装依赖

```bash
cd /Users/zhaoliyan/PycharmProjects/selvole
uv sync
```

## 2️⃣ 配置环境

```bash
# 已自动创建 .env 文件，请验证配置
cat .env
```

关键变量：
- `TELEGRAM_BOT_TOKEN` ✅ 已配置
- `DASHSCOPE_API_TOKEN` ✅ 已配置
- `DASHSCOPE_MODEL` ✅ 已配置 (glm-5)
- `ANDROID_SDK_DIR` ✅ 已配置

## 3️⃣ 启动Bot

```bash
# 方式1: 直接运行
python3 main.py

# 方式2: 使用启动脚本
./run.sh

# 方式3: 使用uv
uv run python main.py
```

## 4️⃣ 测试Bot

### 本地功能测试（不需要Telegram）

```bash
# 测试验证和命令解析
python3 test_bot.py

# 演示完整工作流程
python3 demo.py
```

### 在Telegram中测试

1. 打开Telegram
2. 搜索 `@BotFather` 创建新bot或找到现有bot
3. 获取bot的@用户名
4. 向bot发送命令：
   ```
   /start        # 查看欢迎信息
   /help         # 查看帮助
   /aitask <需求> # 执行任务
   ```

## 📝 使用示例

```
/aitask 在应用的设置页面添加一个深色模式的开关按钮。
用户可以点击这个开关来在深色模式和浅色模式之间切换。
深色模式应该使用深灰色背景和浅色文本。
该开关应该位于设置页面的顶部，
并在应用重启后保持用户的选择。
```

## 🔧 项目结构

```
selvole/
├── main.py                  # 入口点
├── bot.py                   # Telegram命令处理
├── config.py                # 配置管理
├── validator.py             # 输入验证
├── workspace_manager.py     # Git操作
├── code_executor.py         # Dashscope API + 代码执行
├── build_manager.py         # Gradle编译
├── message_handler.py       # 消息发送
├── test_bot.py             # 单元测试
├── demo.py                 # 工作流演示
├── .env                    # 环境变量
├── run.sh                  # 启动脚本
└── workspace/              # 用户工作目录
    └── {username}/
        └── zhihu-plus-plus/
```

## 🐛 故障排除

### 问题1: ModuleNotFoundError

```bash
# 解决方案
uv sync
uv run python main.py
```

### 问题2: Git命令不找到

```bash
# 安装Git（Mac）
brew install git

# 或者确保系统PATH正确
which git
```

### 问题3: Android SDK未找到

编辑 `.env`，设置正确的 `ANDROID_SDK_DIR`：

```env
ANDROID_SDK_DIR=/Users/zhaoliyan/Library/Android/sdk
```

### 问题4: API调用失败

检查：
1. 网络连接
2. Token正确性（.env文件）
3. API端点可访问

```bash
# 测试网络
curl -I https://coding.dashscope.aliyuncs.com/apps/anthropic
```

## 📊 监控和日志

查看实时日志：

```bash
# 默认日志级别: INFO
# 修改 .env 中的 LOG_LEVEL=DEBUG 查看详细日志

tail -f bot.log  # 如果配置了文件日志
```

## 🎯 工作流程

```
用户输入 /aitask 需求
   ↓
验证需求 (≥50字)
   ↓
克隆/更新项目
   ↓
获取项目结构
   ↓
调用Dashscope API
   ↓
执行修改脚本
   ↓
Gradle编译APK (10-20分钟)
   ↓
上传APK到Telegram
   ↓
返回完成提示
```

## 💡 优化建议

### 开发模式

```bash
# 增加日志级别
export LOG_LEVEL=DEBUG
python3 main.py
```

### 性能优化

1. **Gradle缓存**: 首次编译会很慢，后续会快很多
2. **并发处理**: 支持多个用户同时发起任务
3. **超时控制**: 自动处理长时间操作

### 错误恢复

- 任务失败时保留完整错误日志
- 支持任务重试
- 自动清理临时文件

## 📚 相关文档

- [完整README](./README.md)
- [环境变量配置](./config.py)
- [Telegram机器人文档](https://core.telegram.org/bots)
- [Dashscope API文档](https://coding.dashscope.aliyuncs.com/)

## ⚡ 快速命令参考

```bash
# 启动
uv run python main.py

# 测试
uv run python test_bot.py
uv run python demo.py

# 检查配置
cat .env

# 查看项目结构
ls -lah .
find workspace/ -type d -maxdepth 2

# 清理工作空间
rm -rf workspace/  # ⚠️ 删除所有用户项目
```

## ✅ 检查清单

在启动前确认：

- [ ] Python 3.13+
- [ ] uv已安装
- [ ] 依赖已同步 (`uv sync`)
- [ ] .env文件正确
- [ ] Telegram Bot Token有效
- [ ] Dashscope API Token有效
- [ ] Git已安装
- [ ] Android SDK已配置
- [ ] 网络连接正常
- [ ] 磁盘空间充足 (>5GB)

## 🚀 启动

```bash
cd /Users/zhaoliyan/PycharmProjects/selvole
uv run python main.py
```

祝你使用愉快！🎉
