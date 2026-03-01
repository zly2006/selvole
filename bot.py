"""Main Telegram bot with command handlers"""
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from config import TELEGRAM_BOT_TOKEN
from logger_config import logger
from validator import validate_prompt, extract_prompt_from_command
from workspace_manager import WorkspaceManager
from code_executor import CodeExecutor
from build_manager import BuildManager
from message_handler import MessageHandler
import asyncio


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    
    # 检测是群组还是私聊
    chat_type = update.effective_chat.type
    is_group = chat_type in ['group', 'supergroup']
    
    message = """👋 欢迎使用 Telegram AI Code Assistant！

🎯 功能说明：
使用 `/aitask <你的需求>` 来自动修改和编译 zhihu-plus-plus 项目

📝 使用示例：
```
/aitask 我想在设置页面添加一个深色模式的开关，这样用户可以手动切换应用的主题。请确保深色模式与浅色模式的颜色搭配协调，并且易于使用。
```

⚠️ 要求：
- 需求描述至少50字，确保意思表达清楚完整
- 首次使用会自动克隆项目（需要网络和磁盘空间）
- 编译APK需要10-15分钟，请耐心等待

💡 工作流程：
1️⃣ 验证你的需求描述
2️⃣ 克隆/更新项目代码
3️⃣ AI分析并生成代码修改
4️⃣ 执行代码修改脚本
5️⃣ 使用Gradle编译APK
6️⃣ 上传APK给你测试
"""
    
    if is_group:
        message += "\n🔰 群组模式：所有进度更新将在本群中显示\n"
    
    message += "\n祝你使用愉快！🚀"
    
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=message
    )


async def aitask_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /aitask command"""
    
    try:
        # 检测是群组还是私聊
        chat_type = update.effective_chat.type
        is_group = chat_type in ['group', 'supergroup']
        chat_name = update.effective_chat.title if is_group else "私聊"
        
        # Extract and validate prompt
        user_input = update.message.text
        prompt = extract_prompt_from_command(user_input)
        
        is_valid, validation_result = validate_prompt(prompt)
        
        if not is_valid:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=validation_result
            )
            return
        
        # Initialize handlers
        username = update.effective_user.username or f"user_{update.effective_user.id}"
        ws_manager = WorkspaceManager(username)
        msg_handler = MessageHandler(update, context)
        
        # 发送初始状态（包含群组或私聊信息）
        location_info = f"📍 位置: {chat_name}" if is_group else ""
        await msg_handler.send_progress(
            f"⏳ 正在处理任务...\n👤 用户: @{username}\n{location_info}".strip()
        )
        
        # Step 1: Ensure repository
        await msg_handler.send_progress("📥 第1步: 克隆/更新项目...")
        repo_ready = await ws_manager.ensure_repo()
        
        if not repo_ready:
            await msg_handler.send_message(
                "❌ 项目克隆失败，请检查网络连接或磁盘空间"
            )
            return
        
        await msg_handler.send_progress("✅ 项目准备完成")
        
        # Step 2: Get project structure
        logger.info("📊 获取项目结构...")
        structure = await ws_manager.get_project_structure()
        
        # Step 3: Execute code modification
        await msg_handler.send_progress("🤖 第2步: AI分析并生成代码修改...")
        executor = CodeExecutor()
        
        execution_success, execution_msg = await executor.execute_task(
            user_prompt=prompt,
            repo_path=ws_manager.repo_path,
            msg_handler=msg_handler,
            username=username
        )
        
        if not execution_success:
            await msg_handler.send_message(f"❌ 代码执行失败: {execution_msg}")
            return
        
        await msg_handler.send_progress("✅ 代码修改完成")
        
        # Step 4: Build APK
        await msg_handler.send_progress("🔨 第3步: 编译APK (需要10-15分钟)...")
        builder = BuildManager(ws_manager.repo_path)
        build_success, build_result = await builder.build_apk("liteDebug")
        
        if not build_success:
            error_msg = f"""❌ APK编译失败

错误信息:
{build_result}

可能的原因:
- 项目配置不完整
- 依赖下载失败
- 代码修改有语法错误

建议：检查控制台日志或联系开发者"""
            await msg_handler.send_message(error_msg)
            return
        
        # Step 5: Send APK
        await msg_handler.send_progress("📤 第4步: 上传APK...")
        apk_path = build_result
        from pathlib import Path
        upload_success = await msg_handler.send_file(Path(apk_path))
        
        if upload_success:
            summary = f"""✅ 任务完成！

📋 任务总结:
- 用户: @{username}
- 需求: {prompt[:100]}...
- APK已上传，请下载并安装测试

🔄 下一步：
1. 下载APK文件
2. 在Android设备上安装（可能需要允许未知来源）
3. 测试新增功能
4. 给我反馈"""
            
            await msg_handler.send_message(summary)
        
    except Exception as e:
        logger.error(f"❌ 命令处理异常: {e}")
        msg_handler = MessageHandler(context)
        await msg_handler.send_message(f"❌ 处理出错: {str(e)}")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    help_text = """📚 帮助文档

**可用命令:**
/start - 显示欢迎信息
/help - 显示此帮助信息
/aitask <需求> - 执行AI代码修改任务

**/aitask 使用指南:**

✅ 好的例子:
```
/aitask 我想在应用的主设置页面添加一个深色模式开关。用户可以通过点击这个开关来在深色模式和浅色模式之间切换。深色模式应该使用深灰色背景和浅文本，以减少眼睛疲劳。请确保修改不会破坏现有功能。
```

❌ 不好的例子:
```
/aitask 添加深色模式
/aitask 修改代码
```

**常见问题:**

Q: 为什么编译这么慢？
A: 首次编译需要下载Gradle和所有依赖，可能需要10-20分钟

Q: APK太大了吗？
A: 正常的Android应用APK通常是10-100MB

Q: 我的需求没有实现？
A: 尝试提供更详细的描述，包括具体的UI位置、交互方式等

需要更多帮助请联系开发者"""
    
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=help_text
    )


async def main():
    """Start the bot"""
    logger.info("🤖 启动Telegram Bot...")
    
    # Create application
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("aitask", aitask_command))
    
    logger.info("✅ Bot命令已注册")
    
    # Start polling (blocking call)
    logger.info("🚀 开始轮询消息...")
    async with application:
        await application.start()
        await application.updater.start_polling(allowed_updates=["message", "edited_message"])
        try:
            await asyncio.sleep(float('inf'))
        finally:
            await application.updater.stop()
            await application.stop()


