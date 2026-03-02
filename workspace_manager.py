"""Workspace management"""

import asyncio
import subprocess
from pathlib import Path
from config import WORKSPACE_ROOT, GITHUB_REPO
from logger_config import logger


class WorkspaceManager:
    """Manage user workspace and git operations"""

    def __init__(self, username: str):
        self.username = username
        self.workspace_path = WORKSPACE_ROOT / username
        self.repo_path = self.workspace_path / "zhihu-plus-plus"

    async def ensure_repo(self) -> bool:
        """Clone or update repository"""
        try:
            if self.repo_path.exists():
                logger.info(f"📁 仓库已存在，更新中: {self.repo_path}")
                return await self._git_pull()
            else:
                logger.info(f"📥 克隆仓库到: {self.repo_path}")
                return await self._git_clone()
        except Exception as e:
            logger.error(f"❌ 仓库操作失败: {e}")
            return False

    async def _git_clone(self) -> bool:
        """Clone repository"""
        self.workspace_path.mkdir(parents=True, exist_ok=True)

        try:
            result = await asyncio.to_thread(
                subprocess.run,
                ["git", "clone", GITHUB_REPO, str(self.repo_path)],
                capture_output=True,
                text=True,
                timeout=300,
            )

            if result.returncode == 0:
                logger.info(f"✅ 仓库克隆成功")
                return True
            else:
                logger.error(f"❌ Git clone failed: {result.stderr}")
                return False
        except subprocess.TimeoutExpired:
            logger.error("❌ 克隆超时（5分钟）")
            return False
        except Exception as e:
            logger.error(f"❌ 克隆失败: {e}")
            return False

    async def _git_pull(self) -> bool:
        """Update repository"""
        try:
            result = await asyncio.to_thread(
                subprocess.run,
                ["git", "pull"],
                cwd=str(self.repo_path),
                capture_output=True,
                text=True,
                timeout=60,
            )

            if result.returncode == 0:
                logger.info(f"✅ 仓库更新成功")
                return True
            else:
                logger.error(f"❌ Git pull failed: {result.stderr}")
                return False
        except Exception as e:
            logger.error(f"❌ 更新失败: {e}")
            return False

    async def get_project_structure(self) -> str:
        """Get project structure for context"""
        try:
            result = await asyncio.to_thread(
                subprocess.run,
                [
                    "find",
                    str(self.repo_path),
                    "-type",
                    "f",
                    "-name",
                    "*.kt",
                    "-o",
                    "-name",
                    "*.java",
                ],
                capture_output=True,
                text=True,
                timeout=10,
            )

            if result.returncode == 0:
                files = result.stdout.strip().split("\n")[:20]  # First 20 files
                return "\n".join(files)
            return ""
        except Exception as e:
            logger.error(f"❌ 获取项目结构失败: {e}")
            return ""
