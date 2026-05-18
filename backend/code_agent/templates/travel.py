def get_travel_template(project_dir: str) -> dict[str, str]:
    backend_app = """
from __future__ import annotations
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

class DestinationService:
    DATA = [
        {"id": 1, "name": "Hangzhou", "budget": "mid", "days": 3, "tag": "Cultural Heritage", "image": "https://images.unsplash.com/photo-1543852786-1cf6624b9987?w=400"},
        {"id": 2, "name": "Chengdu", "budget": "low", "days": 2, "tag": "Leisure & Food", "image": "https://images.unsplash.com/photo-1599307767316-776533bb941c?w=400"},
        {"id": 3, "name": "Sanya", "budget": "high", "days": 4, "tag": "Tropical Paradise", "image": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=400"},
    ]

    @classmethod
    def list(cls, budget=None):
        if not budget: return cls.DATA
        return [x for x in cls.DATA if x["budget"].lower() == budget.lower()]

@app.route("/api/health")
def health():
    return jsonify({"status": "healthy", "version": "1.0.0"})

@app.route("/api/destinations")
def get_destinations():
    budget = request.args.get("budget", "")
    return jsonify(DestinationService.list(budget))

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)
""".lstrip()

    frontend_index = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Wanderlust | Premium Travel</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary: #6366f1;
            --secondary: #a855f7;
            --bg: #0f172a;
            --card-bg: rgba(30, 41, 59, 0.7);
            --text: #f1f5f9;
        }
        * { margin:0; padding:0; box-sizing: border-box; }
        body { 
            font-family: 'Outfit', sans-serif; 
            background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
            color: var(--text);
            min-height: 100vh;
            padding: 40px 20px;
        }
        .container { max-width: 1000px; margin: 0 auto; }
        header { text-align: center; margin-bottom: 60px; }
        h1 { font-size: 3rem; font-weight: 600; background: linear-gradient(to right, #818cf8, #c084fc); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 10px; }
        p.subtitle { color: #94a3b8; font-size: 1.1rem; }
        
        .controls { display: flex; justify-content: center; gap: 15px; margin-bottom: 40px; }
        select { 
            background: var(--card-bg); border: 1px solid #334155; color: white; padding: 10px 20px; 
            border-radius: 12px; backdrop-filter: blur(10px); outline: none; transition: 0.3s; cursor: pointer;
        }
        select:hover { border-color: var(--primary); }
        
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 30px; }
        .card { 
            background: var(--card-bg); border-radius: 24px; padding: 20px; border: 1px solid rgba(255,255,255,0.1);
            backdrop-filter: blur(12px); transition: transform 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            overflow: hidden; cursor: pointer;
        }
        .card:hover { transform: translateY(-10px); border-color: rgba(99, 102, 241, 0.5); box-shadow: 0 20px 40px rgba(0,0,0,0.3); }
        .card img { width: 100%; height: 180px; object-fit: cover; border-radius: 16px; margin-bottom: 20px; }
        .card h3 { font-size: 1.5rem; margin-bottom: 8px; }
        .card .tag { display: inline-block; padding: 4px 12px; background: rgba(99, 102, 241, 0.2); color: #818cf8; border-radius: 20px; font-size: 0.8rem; margin-bottom: 15px; }
        .card .meta { display: flex; justify-content: space-between; color: #94a3b8; font-size: 0.9rem; }
        
        @keyframes fadeIn { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
        .card { animation: fadeIn 0.8s ease backwards; }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Explore Essence</h1>
            <p class="subtitle">Handpicked destinations for your next premium escape.</p>
        </header>
        
        <div class="controls">
            <select id="budgetFilter">
                <option value="">All Budgets</option>
                <option value="low">Economic</option>
                <option value="mid">Standard</option>
                <option value="high">Luxury</option>
            </select>
        </div>

        <div class="grid" id="destGrid"></div>
    </div>

    <script>
        const grid = document.getElementById('destGrid');
        const filter = document.getElementById('budgetFilter');

        async function load(budget = '') {
            grid.innerHTML = '<p style="grid-column: 1/-1; text-align: center; color: #64748b;">Loading amazing places...</p>';
            try {
                const res = await fetch(`http://127.0.0.1:5001/api/destinations${budget ? '?budget='+budget : ''}`);
                const data = await res.json();
                grid.innerHTML = '';
                data.forEach((item, index) => {
                    const card = document.createElement('div');
                    card.className = 'card';
                    card.style.animationDelay = `${index * 0.1}s`;
                    card.innerHTML = `
                        <img src="${item.image}" alt="${item.name}">
                        <span class="tag">${item.tag}</span>
                        <h3>${item.name}</h3>
                        <div class="meta">
                            <span>${item.days} Days Trip</span>
                            <span style="text-transform: capitalize;">${item.budget} Budget</span>
                        </div>
                    `;
                    grid.appendChild(card);
                });
            } catch (err) {
                grid.innerHTML = '<p style="grid-column: 1/-1; text-align: center; color: #ef4444;">Failed to load. Is the backend running?</p>';
            }
        }

        filter.addEventListener('change', (e) => load(e.target.value));
        load();
    </script>
</body>
</html>
""".lstrip()

    return {
        f"{project_dir}/backend/app.py": backend_app,
        f"{project_dir}/backend/requirements.txt": "flask==3.0.3\nflask-cors==4.0.1\npytest==8.3.2\n",
        f"{project_dir}/frontend/index.html": frontend_index,
        f"{project_dir}/README.md": f"# {project_dir}\\nPremium travel showcase.",
    }
