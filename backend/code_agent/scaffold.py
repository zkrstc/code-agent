import re
from .templates.travel import get_travel_template
from .templates.food import get_food_template
from .templates.blog import get_blog_template
from .templates.library import get_library_template

class ScaffoldManager:
    def __init__(self, default_test_command: str):
        self.default_test_command = default_test_command
        self.templates = {
            "travel": get_travel_template,
            "food": get_food_template,
            "blog": get_blog_template,
            "library": get_library_template,
        }

    def detect_and_build_plan(self, task: str):
        """
        Detect project type from task and return (analysis, operations, test_commands) or None
        """
        project_type, project_dir = self._detect_project_scaffold(task)
        if project_type is None:
            return None

        template_fn = self.templates.get(project_type)
        if not template_fn:
            return None

        files = template_fn(project_dir)
        analysis = f"Detected {project_type} scaffold task. Creating structured project in '{project_dir}'."

        operations = [
            {
                "file_path": path,
                "start_line": 1,
                "end_line": 0,
                "new_text": content,
            }
            for path, content in files.items()
        ]

        test_commands = []
        if project_type == "travel":
            test_commands = [f"pytest -q {project_dir}/backend/tests"]
        
        return analysis, operations, test_commands

    def _detect_project_scaffold(self, task: str) -> tuple[str | None, str]:
        lowered = task.lower()
        build_keywords = ["开发", "创建", "新建", "搭建", "生成", "构建", "build", "create", "scaffold"]
        site_keywords = ["网站", "站点", "网页", "web", "website", "前后端", "全栈", "网"]
        
        has_build = any(item in lowered for item in build_keywords)
        has_site = any(item in lowered for item in site_keywords)
        
        # Determine project type
        project_type = None
        if any(item in lowered for item in ["旅游", "旅行", "travel", "trip"]):
            project_type = "travel"
        elif any(item in lowered for item in ["外卖", "点餐", "food", "delivery", "takeout"]):
            project_type = "food"
        elif any(item in lowered for item in ["博客", "日志", "blog"]):
            project_type = "blog"
        elif any(item in lowered for item in ["图书", "图书馆", "书店", "library", "bookstore", "books"]):
            project_type = "library"

        # If it's an empty repo or explicitly starting from scratch, be aggressive
        if project_type and (has_build or has_site or "从0开始" in task):
            pass
        elif not (has_build and has_site and project_type):
            return None, ""

        # Derive project directory
        explicit_name = re.search(r"(?:项目名|项目名称|名称|名字)\s*[:：]\s*([a-zA-Z0-9_-]{3,40})", task)
        if explicit_name:
            project_dir = explicit_name.group(1).lower()
        else:
            project_dir = f"{project_type}-site"

        return project_type, project_dir
