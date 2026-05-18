# Python 路径与 Pytest 实战实验室

欢迎来到这个实验室！通过本项目，你将通过代码实操掌握以下三个核心技能：

## 1. 现代路径处理：`pathlib`
在 Python 3 中，我们不再推荐使用 `os.path.join`，而是使用更直观、跨平台的 `pathlib`。
- **`/` 运算符**：像打字一样拼接路径 (`path / "subdir" / "file.txt"`)
- **`.parent`**：获取父目录，可以链式调用 (`path.parent.parent`)
- **`.resolve()`**：将相对路径转为绝对路径，并处理符号链接。
- **`.exists()`**：检查文件或目录是否存在。

## 2. 动态导入：`sys.path.append`
当你需要从一个非标准目录（比如兄弟目录或父目录的旁边）导入模块时，你需要通过修改 `sys.path` 来告诉 Python 解释器去哪里找。
- 我们会练习如何配合 `__file__` 动态计算出目标路径。

## 3. 自动化测试：`pytest`
作为现代 Python 的工业标准，`pytest` 让测试变得非常简单。
- **断言机制**：直接使用 `assert` 关键字，不再需要专门记库函数。
- **测试发现**：它会自动找到以 `test_` 开头的文件和函数。

---

## 快速开始
1. 观察 `src/path_magic.py` 中的逻辑实现。
2. 观察 `tests/test_paths.py` 如何利用路径特性来验证代码。
3. 在终端运行 `pytest` 来查看所有测试是否通过：
   ```bash
   cd projects/learnpathandpytest
   pytest
   ```
