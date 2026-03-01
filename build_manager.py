"""Build system management"""
import asyncio
import subprocess
from pathlib import Path
from config import ANDROID_SDK_DIR
from logger_config import logger


class BuildManager:
    """Manage Gradle builds and APK generation"""
    
    def __init__(self, repo_path: Path):
        self.repo_path = repo_path
        self.apk_output_dir = repo_path / "app" / "build" / "outputs" / "apk"
    
    async def build_apk(self, variant: str = "liteDebug") -> tuple[bool, str]:
        """
        Build APK using Gradle.
        
        Args:
            variant: Build variant (debug/release)
            
        Returns:
            (success, apk_path_or_error)
        """
        try:
            logger.info(f"🔨 开始编译APK ({variant})...")
            
            # Set Android SDK environment
            env = __import__("os").environ.copy()
            if ANDROID_SDK_DIR:
                env["ANDROID_SDK_ROOT"] = ANDROID_SDK_DIR
                env["ANDROID_HOME"] = ANDROID_SDK_DIR
            
            # Run gradle build
            cmd = ["./gradlew", f"assemble{variant.capitalize()}"]
            
            result = await asyncio.to_thread(
                subprocess.run,
                cmd,
                cwd=str(self.repo_path),
                capture_output=True,
                text=True,
                timeout=600,  # 10 minutes
                env=env
            )
            
            if result.returncode == 0:
                apk_path = self._find_apk(variant)
                if apk_path:
                    logger.info(f"✅ APK编译成功: {apk_path}")
                    return True, str(apk_path)
                else:
                    logger.error("❌ 找不到编译输出的APK")
                    return False, "编译成功但找不到APK文件"
            else:
                error = self._parse_gradle_error(result.stderr)
                logger.error(f"❌ Gradle编译失败: {error}")
                return False, f"编译失败:\n{error}"
        
        except subprocess.TimeoutExpired:
            logger.error("❌ 编译超时（10分钟）")
            return False, "编译超时（10分钟）"
        except Exception as e:
            logger.error(f"❌ 编译异常: {e}")
            return False, f"编译异常: {str(e)}"
    
    def _find_apk(self, variant: str) -> Path | None:
        """Find compiled APK"""
        variant_dir = self.apk_output_dir
        
        if variant_dir.exists():
            apk_files = list(variant_dir.glob("**/*.apk"))
            if apk_files:
                return apk_files[0]
        
        return None
    
    def _parse_gradle_error(self, stderr: str) -> str:
        """Extract key error messages from Gradle output"""
        lines = stderr.split("\n")
        errors = []
        
        for i, line in enumerate(lines):
            if "error:" in line.lower():
                # Include context around error
                errors.append(line.strip())
                if i + 1 < len(lines):
                    errors.append(lines[i + 1].strip())
        
        if errors:
            return "\n".join(errors[:10])  # First 10 error lines
        
        # Return last non-empty lines if no specific errors found
        non_empty = [l.strip() for l in lines if l.strip()]
        return "\n".join(non_empty[-5:])
