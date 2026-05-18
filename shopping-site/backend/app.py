from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # 允许跨域，方便前端开发

# 模拟商品数据库
products = [
    {
        "id": 1,
        "name": "极简智能手表",
        "price": 1299,
        "description": "现代科技与极简美学的完美结合。",
        "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=500&q=80"
    },
    {
        "id": 2,
        "name": "复古机械键盘",
        "price": 899,
        "description": "清脆触感，重温经典打字体验。",
        "image": "https://images.unsplash.com/photo-1511467687858-23d96c32e4ae?w=500&q=80"
    },
    {
        "id": 3,
        "name": "降噪无线耳机",
        "price": 1999,
        "description": "置身宁静，享受纯粹音质。",
        "image": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500&q=80"
    },
    {
        "id": 4,
        "name": "极简陶艺花瓶",
        "price": 450,
        "description": "为家居增添一份自然艺术气息。",
        "image": "https://images.unsplash.com/photo-1581783898377-1c85bf937427?w=500&q=80"
    }
]

@app.route('/api/products', methods=['GET'])
def get_products():
    return jsonify(products)

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "message": "Shopping API is running"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
