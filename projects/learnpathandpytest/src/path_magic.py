from pathlib import Path
import sys
import os

class PathLab:
    """
    一个用于演示 pathlib 操作的类
    """
    def __init__(self, base_dir: str = "."):
        # 显式标注 root 为 Path 类型，方便 VS Code 识别
        self.root: Path = Path(base_dir).resolve()

    def get_parent_dir(self):
        """演示如何获取父目录"""
        return self.root.parent

    def join_path(self, *parts):
        """演示使用 / 符号进行路径拼接 (现代 pathlib 方式)"""
        current = self.root
        for part in parts:
            current = current / part
        return current

    def os_join_demo(self, *parts):
        """演示传统的 os.path.join 方式"""
        # 注意：os.path.join 返回的是字符串，而不是路径对象
        return os.path.join(str(self.root), *parts)

    def list_files(self, pattern="*"):
        """演示如何搜索文件 (glob)"""
        return list(self.root.glob(pattern))

    def create_relative_file_path(self, rel_path: str):
        """演示如何相对于某个根目录查找或创建路径对象"""
        return self.root / rel_path

def add_to_sys_path(directory: Path):
    """
    演示动态添加搜索路径
    这通常用于跨模块导入
    """
    dir_str = str(directory.resolve())
    if dir_str not in sys.path:
        sys.path.append(dir_str)
        return True
    return False
