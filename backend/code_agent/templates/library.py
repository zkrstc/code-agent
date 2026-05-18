def get_library_template(project_dir: str) -> dict[str, str]:
    backend_app = """
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

class BookService:
    _BOOKS = [
        {"id": 1, "title": "The Art of Automation", "author": "Agent X", "category": "Technology", "status": "Available", "cover": "https://images.unsplash.com/photo-1589998059171-d88d36a59681?w=400"},
        {"id": 2, "title": "Design Systems for AI", "author": "UX Master", "category": "Design", "status": "Borrowed", "cover": "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?w=400"},
        {"id": 3, "title": "Pythonic Patterns", "author": "Guido's Disciple", "category": "Coding", "status": "Available", "cover": "https://images.unsplash.com/photo-1512820790803-83ca734da794?w=400"},
    ]
    @classmethod
    def find_all(cls): return cls._BOOKS

@app.route("/api/books")
def list_books():
    return jsonify(BookService.find_all())

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5003)
""".lstrip()

    frontend_html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Bibliotech | Modern Library</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600&display=swap" rel="stylesheet">
    <style>
        :root { --accent: #10b981; --dark: #0f172a; --card: #ffffff; }
        body { font-family: 'Outfit', sans-serif; background: #f1f5f9; color: var(--dark); padding: 50px 20px; }
        .container { max-width: 1200px; margin: 0 auto; }
        header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 50px; }
        h1 { font-size: 2rem; color: var(--dark); }
        .book-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 30px; }
        .book-card { 
            background: var(--card); border-radius: 16px; box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1);
            overflow: hidden; transition: 0.3s; display: flex; flex-direction: column;
        }
        .book-card:hover { transform: translateY(-8px); box-shadow: 0 20px 25px -5px rgba(0,0,0,0.1); }
        .cover { height: 350px; overflow: hidden; position: relative; }
        .cover img { width: 100%; height: 100%; object-fit: cover; }
        .status { position: absolute; top: 15px; right: 15px; padding: 5px 15px; border-radius: 20px; font-size: 0.8rem; font-weight: 600; }
        .status.available { background: #dcfce7; color: #166534; }
        .status.borrowed { background: #fee2e2; color: #991b1b; }
        .info { padding: 20px; flex-grow: 1; }
        .author { color: #64748b; font-size: 0.9rem; margin-bottom: 5px; }
        .title { font-size: 1.25rem; font-weight: 600; margin-bottom: 15px; }
        .btn-rent { 
            width: 100%; background: var(--dark); color: white; border: none; padding: 12px; 
            border-radius: 10px; cursor: pointer; font-weight: 600; transition: 0.2s;
        }
        .btn-rent:hover { opacity: 0.9; }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Bibliotech</h1>
        </header>
        <div class="book-grid" id="books"></div>
    </div>
    <script>
        fetch('http://127.0.0.1:5003/api/books')
            .then(res => res.json())
            .then(data => {
                const booksEl = document.getElementById('books');
                data.forEach(book => {
                    const el = document.createElement('div');
                    el.className = 'book-card';
                    el.innerHTML = `
                        <div class="cover">
                            <img src="${book.cover}" alt="${book.title}">
                            <span class="status ${book.status.toLowerCase()}">${book.status}</span>
                        </div>
                        <div class="info">
                            <p class="author">${book.author}</p>
                            <h3 class="title">${book.title}</h3>
                            <button class="btn-rent" ${book.status === 'Borrowed' ? 'disabled style="background:#cbd5e1"' : ''}>
                                ${book.status === 'Borrowed' ? 'Waitlist' : 'Borrow Book'}
                            </button>
                        </div>
                    `;
                    booksEl.appendChild(el);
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
        f"{project_dir}/README.md": f"# {project_dir}\\nModern Library System.",
    }
