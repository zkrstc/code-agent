from __future__ import annotations

import os
import numpy as np
from sqlalchemy import create_engine, Column, Integer, String, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from pgvector.sqlalchemy import Vector
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 数据库连接配置
# 格式: postgresql://用户名:密码@主机:端口/数据库名
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:123456@localhost:5432/postgres")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 定义模型
class CodeEmbedding(Base):
    __tablename__ = 'code_embeddings'
    
    id = Column(Integer, primary_key=True)
    file_path = Column(String(255))
    content = Column(String)
    # 定义一个 3 维向量列用于演示 (在实际项目中通常是 1536 维)
    embedding = Column(Vector(3))

def test_pgvector():
    print("--- PostgreSQL 向量存储测试 ---")
    
    # 1. 确保 pgvector 扩展已启用
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
        print("[1] 已确认加载 pgvector 扩展")

    # 2. 创建表
    Base.metadata.drop_all(bind=engine) # 测试前清空旧表
    Base.metadata.create_all(bind=engine)
    print("[2] 已创建测试表 code_embeddings")

    # 3. 准备测试数据 (模拟 3 个代码块的向量)
    # 我们用三个简单的坐标表示空间位置
    data = [
        {"file_path": "auth.py", "content": "login logic", "embedding": [1.0, 0.0, 0.0]}, # X 轴
        {"file_path": "db.py", "content": "database connection", "embedding": [0.0, 1.0, 0.0]}, # Y 轴
        {"file_path": "ui.js", "content": "button component", "embedding": [0.0, 0.0, 1.0]}  # Z 轴
    ]

    db = SessionLocal()
    try:
        # 4. 插入向量
        for item in data:
            record = CodeEmbedding(**item)
            db.add(record)
        db.commit()
        print("[3] 已成功存入 3 条带向量的数据")

        # 5. 执行相似度搜索
        # 搜索一个靠近 [0.9, 0.1, 0] 的向量 (也就是应该最靠近 auth.py)
        query_embedding = [0.9, 0.1, 0.0]
        print(f"\n[4] 正在搜索最接近 {query_embedding} 的代码...")
        
        # 使用 L2 距离 (欧氏距离) 进行搜索 (<-> 运算符)
        results = db.query(CodeEmbedding).order_by(
            CodeEmbedding.embedding.l2_distance(query_embedding)
        ).limit(2).all()

        for i, res in enumerate(results):
            dist = np.linalg.norm(np.array(res.embedding) - np.array(query_embedding))
            print(f"   命中 {i+1}: {res.file_path} (内容: {res.content}) | 欧氏距离: {dist:.4f}")

    except Exception as e:
        print(f"\n[!] 运行出错: {e}")
        print("\n提示: 如果报错 'column vector does not exist'，请确认你的 PostgreSQL 已安装 pgvector 插件。")
    finally:
        db.close()

if __name__ == "__main__":
    test_pgvector()
