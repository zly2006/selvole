"""Telegram message handler"""
import asyncio
from pathlib import Path
from typing import Optional
from config import TELEGRAM_MAX_MESSAGE_LENGTH
from logger_config import logger


class MessageHandler:
    """Handle Telegram message sending and file uploads"""
    
    def __init__(self, update, context):
        self.update = update
        self.context = context
        self.last_message_id = None  # 追踪最后一条消息ID用于编辑
        self.is_group = update.effective_chat.type in ['group', 'supergroup']  # 是否是群组
    
    async def send_message(self, text: str, reply_to_message_id: int = None) -> Optional[int]:
        """
        Send message, automatically split if too long.
        
        Args:
            text: Message text
            reply_to_message_id: Reply to message ID
            
        Returns:
            Message ID if successful, None otherwise
        """
        try:
            if len(text) <= TELEGRAM_MAX_MESSAGE_LENGTH:
                message = await self.context.bot.send_message(
                    chat_id=self.update.effective_chat.id,
                    text=text,
                    reply_to_message_id=reply_to_message_id
                )
                self.last_message_id = message.message_id
                return message.message_id
            else:
                # Split message
                return await self._send_split_message(text, reply_to_message_id)
        
        except Exception as e:
            logger.error(f"❌ 发送消息失败: {e}")
            return None
    
    async def edit_message(self, message_id: int, text: str) -> bool:
        """
        Edit an existing message.
        
        Args:
            message_id: Message ID to edit
            text: New message text
            
        Returns:
            Success status
        """
        try:
            # Telegram限制：编辑的消息不能超过4096字符
            if len(text) > TELEGRAM_MAX_MESSAGE_LENGTH:
                text = text[:TELEGRAM_MAX_MESSAGE_LENGTH - 100] + "\n\n...(消息过长，已截断)"
            
            await self.context.bot.edit_message_text(
                chat_id=self.update.effective_chat.id,
                message_id=message_id,
                text=text
            )
            return True
        
        except Exception as e:
            logger.error(f"❌ 编辑消息失败: {e}")
    
    async def _send_split_message(
        self,
        text: str,
        reply_to_message_id: int = None
    ) -> bool:
        """Send long message in chunks"""
        try:
            chunks = []
            current_chunk = ""
            
            for line in text.split("\n"):
                if len(current_chunk) + len(line) + 1 > TELEGRAM_MAX_MESSAGE_LENGTH:
                    if current_chunk:
                        chunks.append(current_chunk)
                    current_chunk = line
                else:
                    current_chunk += ("\n" if current_chunk else "") + line
            
            if current_chunk:
                chunks.append(current_chunk)
            
            for i, chunk in enumerate(chunks):
                await self.context.bot.send_message(
                    chat_id=self.update.effective_chat.id,
                    text=chunk,
                    reply_to_message_id=reply_to_message_id if i == 0 else None
                )
                await asyncio.sleep(0.5)  # Rate limiting
            
            logger.info(f"✅ 分割消息发送成功 ({len(chunks)} 条)")
            return True
        
        except Exception as e:
            logger.error(f"❌ 分割消息发送失败: {e}")
            return False
    
    async def send_file(self, file_path: Path) -> bool:
        """
        Send file to user.
        
        Args:
            file_path: Path to file
            
        Returns:
            Success status
        """
        try:
            if not file_path.exists():
                logger.error(f"❌ 文件不存在: {file_path}")
                return False
            
            file_size = file_path.stat().st_size
            
            # Check size (Telegram limit is ~50MB for documents)
            if file_size > 50 * 1024 * 1024:
                await self.send_message(
                    f"⚠️ 文件过大 ({file_size / 1024 / 1024:.1f}MB)，请重新编译"
                )
                return False
            
            logger.info(f"📤 上传文件: {file_path.name} ({file_size / 1024 / 1024:.1f}MB)")
            
            with open(file_path, "rb") as f:
                await self.context.bot.send_document(
                    chat_id=self.update.effective_chat.id,
                    document=f,
                    filename=file_path.name,
                    read_timeout=30,
                    write_timeout=30,
                    connect_timeout=3,
                    pool_timeout=3,
                )
            
            logger.info(f"✅ 文件上传成功")
            return True
        
        except Exception as e:
            logger.error(f"❌ 文件上传失败: {e}")
            await self.send_message(f"❌ 文件上传失败: {str(e)}")
            return False
    
    async def send_progress(self, status: str) -> bool:
        """Send progress update"""
        try:
            # 在群组中，添加用户提及以便通知
            if self.is_group:
                username = self.update.effective_user.username
                if username:
                    status = f"@{username} {status}"
            
            message = await self.context.bot.send_message(
                chat_id=self.update.effective_chat.id,
                text=status
            )
            self.last_message_id = message.message_id
            return True
        except Exception as e:
            logger.error(f"❌ 发送进度失败: {e}")
            return False
    
    def format_group_message(self, text: str) -> str:
        """
        Format message for group chats by adding user mention.
        
        Args:
            text: Original message text
            
        Returns:
            Formatted message with user mention if in group
        """
        if not self.is_group:
            return text
        
        username = self.update.effective_user.username
        if username:
            # 在消息开头添加@用户
            return f"@{username}\n{text}"
        return text
