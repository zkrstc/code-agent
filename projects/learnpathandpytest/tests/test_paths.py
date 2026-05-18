from pathlib import Path
import sys
import os
import pytest

# 模拟真实的跨目录导入场景
# 我们需要把 src 目录加入到 sys.path 才能直接 import path_magic
current_file = Path(__file__).resolve()
project_root = current_file.parent.parent
src_dir = project_root / "src"

sys.path.append(str(src_dir))
try:
    import path_magic # type: ignore
    from path_magic import PathLab, add_to_sys_path
except ImportError:
    pass

def test_path_resolve():
    """验证 .resolve() 能生成绝对路径"""
    lab: PathLab = PathLab(".")
    assert lab.root.is_absolute()
    # 在 windows 下，路径通常包含驱动器号 (如 C: 或 F:)
    assert len(str(lab.root)) > 2

def test_path_joining():
    """验证 / 拼接符号的正确性"""
    lab = PathLab("C:/temp") if sys.platform == "win32" else PathLab("/tmp")
    result = lab.join_path("subdir", "data.json")
    
    # 验证拼接结果
    assert result.name == "data.json"
    assert result.parent.name == "subdir"
    
    # pathlib 会自动处理不同系统的斜杠 (Windows 用 \, Linux 用 /)
    # 通过比较对象而非字符串来保持兼容性
    assert result == lab.root / "subdir" / "data.json"

def test_os_path_join():
    """验证 os.path.join 的学习成果"""
    lab = PathLab("C:/temp") if sys.platform == "win32" else PathLab("/tmp")
    
    # 传统方式拼接
    result_str = lab.os_join_demo("subdir", "config.xml")
    
    # 验证返回值是字符串
    assert isinstance(result_str, str)
    
    # 验证拼接逻辑是否一致
    expected = os.path.join(str(lab.root), "subdir", "config.xml")
    assert result_str == expected

def test_sys_path_manipulation():
    """验证 sys.path.append 的学习成果"""
    test_dir = Path("./some_fake_lib").resolve()
    
    # 初始状态不在路径中
    assert str(test_dir) not in sys.path
    
    # 调用我们的工具函数
    added = add_to_sys_path(test_dir)
    assert added is True
    assert str(test_dir) in sys.path
    
    # 重复添加应返回 False
    re_added = add_to_sys_path(test_dir)
    assert re_added is False

def test_real_world_import():
    """实战演练：动态添加路径并导入模块"""
    # 1. 找到 extra_libs 的绝对路径
    extra_libs_dir = Path(__file__).resolve().parent.parent / "extra_libs"
    
    # 2. 将其加入 sys.path
    add_to_sys_path(extra_libs_dir)
    
    # 3. 现在我们可以像导入普通库一样导入它了！
    # 尽管 extra_libs 并不在当前目录下
    import secret_tool
    
    result = secret_tool.secret_function()
    assert "secret from extra_libs" in result
    print(f"\n成功调用了外部函数: {result}")

def test_pytest_basics():
    """最基本的 pytest 学习演示"""
    x = "hello"
    y = "hello world"
    
    # pytest 只需要简单的 assert
    assert x in y
    assert x != y
    
    # 演示异常捕获 (进阶用法)
    with pytest.raises(ZeroDivisionError):
        1 / 0
