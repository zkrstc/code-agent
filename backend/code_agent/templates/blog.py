def get_blog_template(project_dir: str) -> dict[str, str]:
    backend_app = """
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

POSTS = [
    {"id": 1, "title": "我的第一篇博客", "content": "这是博客的内容...", "author": "Admin"},
    {"id": 2, "title": "Python 学习笔记", "content": "今天学习了 Flask...", "author": "Coder"},
]

@app.get("/api/posts")
def get_posts():
    return jsonify(POSTS)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5003)
""".lstrip()

    frontend_html = """
<!DOCTYPE html>
<html lang="zh">
<head>
    <meta charset="UTF-8">
    <title>个人博客</title>
    <style>
        body { font-family: sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
        .post { border-bottom: 1px solid #ccc; padding: 10px 0; }
    </style>
</head>
<body>
    <h1>我的博客</h1>
    <div id="posts"></div>
    <script>
        fetch('http://127.0.0.1:5003/api/posts')
            .then(res => res.json())
            .then(data => {
                const postsEl = document.getElementById('posts');
                data.forEach(post => {
                    const el = document.createElement('div');
                    el.className = 'post';
                    el.innerHTML = `<h3>${post.title}</h3><p>${post.content}</p><small>作者: ${post.author}</small>`;
                    postsEl.appendChild(el);
                });
            });
    </script>
</body>
</html>
""".lstrip()

    return {
        f"{project_dir}/backend/app.py": backend_app,
        f"{project_dir}/backend/requirements.txt": "flask==3.0.3\nflask-cors==4.0.1\n",
        f"{project_dir}/frontend/index.html": frontend_html,
        f"{project_dir}/README.md": f"# {project_dir}\nPersonal blog scaffold.",
    }
