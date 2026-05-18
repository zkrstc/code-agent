def get_food_template(project_dir: str) -> dict[str, str]:
    backend_app = """
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Repository Pattern Simulation
class MenuRepository:
    _ITEMS = [
        {"id": 1, "name": "Spicy Gongbao Chicken", "price": 38, "category": "Sichuan", "rating": 4.8, "img": "https://images.unsplash.com/photo-1525755662778-989d0524087e?w=400"},
        {"id": 2, "name": "Crystal Shrimp Dumplings", "price": 28, "category": "Cantonese", "rating": 4.9, "img": "https://images.unsplash.com/photo-1496116218417-1a781b1c416c?w=400"},
        {"id": 3, "name": "Premium Sushi Platter", "price": 68, "category": "Japanese", "rating": 4.7, "img": "https://images.unsplash.com/photo-1579871494447-9811cf80d66c?w=400"},
    ]
    @classmethod
    def get_all(cls): return cls._ITEMS

@app.route("/api/menu")
def get_menu():
    return jsonify(MenuRepository.get_all())

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5002)
""".lstrip()

    frontend_html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Gourmet Express | Modern Delivery</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;700&display=swap" rel="stylesheet">
    <style>
        :root { --orange: #f97316; --slate: #1e293b; --white: #ffffff; }
        body { font-family: 'Inter', sans-serif; background: #f8fafc; color: var(--slate); padding: 50px 20px; }
        .container { max-width: 1100px; margin: 0 auto; }
        h1 { font-size: 2.5rem; text-align: center; margin-bottom: 50px; color: var(--slate); }
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 30px; }
        .card { 
            background: var(--white); border-radius: 20px; overflow: hidden; 
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1), 0 2px 4px -1px rgba(0,0,0,0.06);
            transition: 0.3s; position: relative;
        }
        .card:hover { transform: translateY(-5px); box-shadow: 0 20px 25px -5px rgba(0,0,0,0.1); }
        .img-container { height: 200px; overflow: hidden; }
        .card img { width: 100%; height: 100%; object-fit: cover; }
        .content { padding: 20px; }
        .price { font-size: 1.5rem; font-weight: 700; color: var(--orange); }
        .name { font-size: 1.25rem; font-weight: 700; margin: 10px 0; }
        .footer { display: flex; justify-content: space-between; align-items: center; margin-top: 15px; }
        .rating { color: #eab308; font-weight: 600; }
        .btn { 
            background: var(--orange); color: white; border: none; padding: 10px 20px; 
            border-radius: 12px; font-weight: 600; cursor: pointer; transition: 0.2s;
        }
        .btn:hover { background: #ea580c; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Gourmet Express</h1>
        <div class="grid" id="menu"></div>
    </div>
    <script>
        fetch('http://127.0.0.1:5002/api/menu')
            .then(res => res.json())
            .then(data => {
                const menuEl = document.getElementById('menu');
                data.forEach(item => {
                    const el = document.createElement('div');
                    el.className = 'card';
                    el.innerHTML = `
                        <div class="img-container"><img src="${item.img}" alt="${item.name}"></div>
                        <div class="content">
                            <span class="rating">★ ${item.rating}</span>
                            <h3 class="name">${item.name}</h3>
                            <div class="footer">
                                <span class="price">￥${item.price}</span>
                                <button class="btn">Add to Cart</button>
                            </div>
                        </div>
                    `;
                    menuEl.appendChild(el);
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
        f"{project_dir}/README.md": f"# {project_dir}\\nPremium food delivery scaffold.",
    }
