"""Code execution with Claude Agent SDK"""

import json
from typing import Optional

from claude_agent_sdk import (
    query,
    ClaudeAgentOptions,
    ResultMessage,
    AssistantMessage,
    TextBlock,
    ThinkingBlock,
    ToolUseBlock,
    SystemMessage,
)
from config import CLAUDE_MODEL
from logger_config import logger
from message_handler import MessageHandler


class CodeExecutor:
    """Execute code modifications using Claude Agent SDK"""

    def __init__(self):
        self.model = CLAUDE_MODEL

    async def execute_task(
        self,
        user_prompt: str,
        repo_path: str,
        username: str,
        msg_handler: Optional[MessageHandler] = None,
    ) -> tuple[bool, str]:
        """
        Execute code modification task using Claude Agent SDK.

        Args:
            user_prompt: User's requirement
            project_structure: Project structure for context
            repo_path: Path to repository

        Returns:
            (success, result_message)
        """
        try:
            logger.info(f"🤖 启动Claude Agent执行任务...")

            # Build the full prompt with context
            full_prompt = f"""你是一个代码修改专家。使用文件操作工具来完成以下任务，用户可能犯错，如果你觉得用户错了，请停下来纠正：

# Zhihu++ Copilot Instructions

本项目名叫Zhihu++，是一个隐私增强的知乎 Android 客户端，支持本地推荐算法、广告屏蔽、内容过滤。

## 构建与测试

```bash
# 验证修改（必须按顺序执行）
./gradlew assembleLiteDebug  # 构建 lite 变体
./gradlew ktlintFormat        # 格式化代码
```

**重要**: 修改后必须先构建验证，再格式化，最后提交。

## 项目结构

- **app**: 主应用（Jetpack Compose UI）
    - `src/main`: 共享代码
    - `src/full`: Full variant（含 NLP）
    - `src/lite`: Lite variant（轻量级）
- **Module**: `sentence_embeddings`（Rust tokenizer，仅 full variant）

### Build Variants
- **lite**: 轻量版 (~4MB)，无 ML 功能，包名 `com.github.zly2006.zhplus.lite`
- **full**: 完整版，含 HanLP NLP，包名 `com.github.zly2006.zhplus`

## 关键约定

### 数据序列化
- **DataHolder** 和 data classes 使用 `camelCase`
- **知乎 API** 返回 `snake_case`
- **自动转换**: `AccountData.fetch*()` 和 `decodeJson()` 内部自动调用 `snake_case2camelCase()`
- 不要手动转换或在 data class 中使用 snake_case

### HTTP 客户端
- 使用 `AccountData.httpClient(context)` 获取配置好的客户端
- Web API 需要 `signFetchRequest(context)` 用于 zse96 v2 签名
- Android API 使用 `AccountData.ANDROID_HEADERS` 和 `ANDROID_USER_AGENT`

### Compose
- Material 3 组件
- 用 `LaunchedEffect` 处理副作用，设置正确的 key
- 用 `collectAsState()` 观察 Flow/StateFlow

### 导航
- 使用 Jetpack Navigation Compose
- 定义 sealed interface `NavDestination` 表示不同页面，包含 route 和参数
- 在编写导航代码前必须检查 NavDestination.kt

## Android 调试标准流程

### 应用启动与验证
```bash
# 1. 检查包名（必须先做）
grep "applicationId" app/build.gradle.kts
# lite variant: com.github.zly2006.zhplus.lite

# 2. 构建并安装
./gradlew assembleLiteDebug
adb install -r app/build/outputs/apk/lite/debug/app-lite-debug.apk

# 3. 启动
adb shell am force-stop com.github.zly2006.zhplus.lite
adb shell monkey -p com.github.zly2006.zhplus.lite -c android.intent.category.LAUNCHER 1

# 4. 等待加载（关键！）
sleep 10

# 5. 截图验证
adb shell screencap -p /sdcard/screenshot.png
adb pull /sdcard/screenshot.png /tmp/screenshot.png
# 使用 view 工具查看

# 6. 测试交互
adb shell input swipe 350 800 350 400  # 上滑
sleep 1
adb shell screencap -p /sdcard/screenshot2.png
adb pull /sdcard/screenshot2.png /tmp/screenshot2.png
```

### UI 调试强制清单
修改 UI 代码后**必须**：
1. ✅ 构建 + 格式化
2. ✅ 安装到设备
3. ✅ 正确启动应用（检查包名！）
4. ✅ 等待加载完成（至少 8-10 秒）
5. ✅ 截图并 adb pull 到本地，注意不要在一个response中同时包括截图和第七步的Read命令，因为截图需要时间，此时要read的文件还不存在。
6. ✅ 使用 Read 工具查看，记得要用ls检查文件是否存在，路径是否正确
7. ✅ 测试交互（滚动、点击）
8. ✅ 再次截图验证
9. ❌ 不对则检查 logcat：`adb logcat | grep -i error`

## 代码风格
- Kotlin Serialization with `@Serializable`
- 只在必要时注释，不过度注释
- ktlint 格式化（14.0.1）

## Code Review
- 每次修改后，必须进行代码 review，等待批准后才能 commit
- 不仅要进行上述所有检查，还要检查是否有代码重复片段，是否有未使用的变量或函数，是否有潜在的性能问题等
- 不仅要检查当前代码，还要把关键地方都grep一下，检查你写的代码是否和其他地方重复了，是否有类似的代码片段可以复用
- 在不降低注释质量的前提下，代码越短越好，避免过度设计和过度抽象

## ⏰重要提醒，在每次编写代码时必须遵守：
- 不得擅自简化代码实现，如果确实有的功能难以实现，停下来等待我的反馈，不要私自修改设计。
- 必须按照上述流程进行调试验证，尤其是 UI 相关的修改，不能跳过任何一步，确保你写的功能正常可用。
- 每次修改完代码后必须进行review，不能直接提交，必须等待我的反馈和批准后才能合并到主分支。


项目路径：{repo_path}

用户需求：
{user_prompt}

请根据项目结构和用户需求进行代码修改。你可以：
- 读取文件来理解项目结构
- 编辑文件进行代码修改
- 查找特定的文件模式
- 执行脚本来测试修改

逐步完成任务，并在每个关键步骤后验证你的修改。"""

            result_messages = []
            final_response = ""

            # Run the agent
            logger.info(f"📡 使用模型: {self.model}")

            # Create the async iterator for agent execution
            agent_stream = query(
                prompt=full_prompt,
                options=ClaudeAgentOptions(
                    model=self.model,
                    cwd=str(repo_path),  # Convert Path to string
                    allowed_tools=[
                        "Read",
                        "Edit",
                        "Glob",
                        "Execute",
                        "WebFetch",
                        "Bash",
                    ],  # Fixed typo
                ),
            )

            # Process each message from the agent
            status_msg_id = None  # 追踪状态消息ID用于编辑

            async for message in agent_stream:
                if isinstance(message, AssistantMessage):
                    for block in message.content:
                        if isinstance(block, TextBlock):
                            print(
                                f"{self.model} {username}:", block.text
                            )  # Claude's reasoning
                            if msg_handler:
                                # 发送新消息显示Claude的回复
                                await msg_handler.send_message(
                                    f"💬 {self.model}:\n{block.text}"
                                )
                        elif isinstance(block, ThinkingBlock):
                            print(
                                f"{self.model} {username} is thinking:", block.thinking
                            )
                        elif isinstance(block, ToolUseBlock):
                            print(
                                f"{self.model} {username} is using tool:",
                                block.name,
                                block.input,
                            )
                        elif isinstance(block, ResultMessage):
                            print(
                                f"{self.model} {username} got result:",
                                block.subtype,
                                block.result,
                            )
                            if msg_handler:
                                result_msg = f"✅ 完成: {block.subtype}"
                                if status_msg_id:
                                    await msg_handler.edit_message(
                                        status_msg_id, result_msg
                                    )
                                else:
                                    status_msg_id = await msg_handler.send_message(
                                        result_msg
                                    )
                            final_response += f"✅ 任务完成: {block.subtype}\n"
                elif isinstance(message, ResultMessage):
                    print(f"Done: {message.subtype}")  # Final result
                elif isinstance(message, SystemMessage):
                    print(f"System: {json.dumps(message.data)}")  # System messages
                result_messages.append(message)

            logger.info(f"✅ Agent任务完成")
            return True, f"✅ 代码修改执行成功！\n\n{final_response}"

        except Exception as e:
            logger.error(f"❌ Agent执行失败: {e}")
            import traceback

            traceback.print_exc()
            return False, f"❌ 执行失败: {str(e)}"
