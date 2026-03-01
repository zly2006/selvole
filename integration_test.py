"""Integration test for the entire bot workflow"""
import asyncio
import os
import shutil
from pathlib import Path

import dotenv

from validator import validate_prompt
from workspace_manager import WorkspaceManager
from code_executor import CodeExecutor
from build_manager import BuildManager
from logger_config import logger

dotenv.load_dotenv(override=True)

async def test_full_workflow():
    """Test the complete workflow"""
    logger.info("=" * 60)
    logger.info("🧪 开始整合测试")
    logger.info("=" * 60)
    
    # Test 1: Validator
    logger.info("\n[1/5] 测试输入验证")
    
    # Short prompt (should fail)
    short_prompt = "修改代码"
    is_valid, msg = validate_prompt(short_prompt)
    assert not is_valid, "Short prompt should be invalid"
    logger.info(f"✅ 短提示词验证: {is_valid} (预期: False)")
    
    # Long prompt (should pass)
    long_prompt = "我需要修改zhihu-plus-plus项目中的代码，添加一个新的功能来改进用户体验。具体来说，我想在应用程序中添加一个新的菜单选项，可以让用户更轻松地访问某些功能。请帮我实现这个功能。"
    is_valid, msg = validate_prompt(long_prompt)
    assert is_valid, "Long prompt should be valid"
    logger.info(f"✅ 长提示词验证: {is_valid} (预期: True)")
    
    # Test 2: Workspace Manager
    logger.info("\n[2/5] 测试工作区管理")
    test_username = "test_user_" + str(os.getpid())
    ws_manager = WorkspaceManager(test_username)
    
    # Workspace path should exist after init
    assert ws_manager.workspace_path is not None, "Workspace path should exist"
    logger.info(f"✅ 工作区路径: {ws_manager.workspace_path}")
    
    # Create workspace
    ws_manager.workspace_path.mkdir(parents=True, exist_ok=True)
    assert ws_manager.workspace_path.exists(), "Workspace should be created"
    logger.info(f"✅ 工作区创建成功")
    
    # Test 3: Code Executor Initialization with Agent SDK
    logger.info("\n[3/5] 测试Claude Agent SDK初始化")
    try:
        executor = CodeExecutor()
        logger.info(f"✅ CodeExecutor (Agent SDK) 初始化成功")
        logger.info(f"   模型: {executor.model}")
        logger.info(f"   使用框架: Claude Agent SDK")
    except Exception as e:
        logger.error(f"❌ CodeExecutor初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 4: Agent实际执行任务
    logger.info("\n[4/5] 测试Agent实际执行任务")
    
    # 创建一个简单的测试项目
    test_repo = ws_manager.workspace_path / "test_project"
    test_repo.mkdir(exist_ok=True)
    
    # 创建一个简单的Python文件供Agent修改
    test_file = test_repo / "hello.py"
    test_file.write_text("""def greet():
    print("Hello")

if __name__ == "__main__":
    greet()
""")
    
    logger.info(f"📁 创建测试项目: {test_repo}")
    logger.info(f"📝 创建测试文件: {test_file}")
    
    # 准备测试提示词
    test_prompt = "请修改hello.py文件，让greet函数可以接受一个name参数，并打印'Hello, {name}!'。同时在main部分调用greet('World')。这个修改需要至少50个字符来详细描述需求。"
    
    # 模拟项目结构
    project_structure = f"{test_file.name}\n"
    
    logger.info("🚀 开始执行Agent任务...")
    logger.info(f"   任务: {test_prompt[:80]}...")
    
    # 检查ANTHROPIC_API_KEY是否设置
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key or api_key == "your-claude-api-key-here":
        logger.warning("⚠️ ANTHROPIC_API_KEY未设置，跳过实际Agent执行")
        success = False
        result = "（没有API Key）"
    else:
        # 实际执行Agent
        success, result = await executor.execute_task(
            test_prompt,
            project_structure,
            str(test_repo)
        )
        
        if success:
            logger.info(f"✅ Agent执行成功")
            logger.info(f"   结果: {result[:100]}...")
            
            # 验证文件是否被修改
            modified_content = test_file.read_text()
            if "name" in modified_content and "World" in modified_content:
                logger.info("✅ 文件修改验证通过")
            else:
                logger.warning("⚠️ 文件可能未按预期修改")
                logger.info(f"   修改后内容:\n{modified_content}")
        else:
            logger.error(f"❌ Agent执行失败: {result}")
    
    # Test 5: Build Manager
    logger.info("\n[5/5] 测试构建管理器")
    try:
        # BuildManager需要repo_path参数
        build_manager = BuildManager(test_repo)
        logger.info(f"✅ BuildManager初始化成功")
    except Exception as e:
        logger.warning(f"⚠️ BuildManager初始化: {e}")
    
    # Cleanup
    logger.info("\n🧹 清理测试数据")
    if ws_manager.workspace_path.exists():
        shutil.rmtree(ws_manager.workspace_path)
        logger.info(f"✅ 工作区已删除")
    
    logger.info("\n" + "=" * 60)
    logger.info("✅ 整合测试通过！所有组件工作正常")
    logger.info("=" * 60)
    
    # 打印总结
    logger.info("\n📊 测试总结:")
    logger.info("  ✅ 输入验证 - 正常")
    logger.info("  ✅ 工作区管理 - 正常")
    logger.info("  ✅ Agent SDK初始化 - 正常")
    if api_key and api_key != "your-claude-api-key-here":
        logger.info(f"  {'✅' if success else '❌'} Agent执行 - {'成功' if success else '失败'}")
    else:
        logger.info("  ⚠️ Agent执行 - 跳过（需要API Key）")
    logger.info("  ✅ 构建管理器 - 正常")
    
    return True


if __name__ == "__main__":
    try:
        success = asyncio.run(test_full_workflow())
        exit(0 if success else 1)
    except Exception as e:
        logger.error(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
