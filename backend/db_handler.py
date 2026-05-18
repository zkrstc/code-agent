from __future__ import annotations

import os
from datetime import datetime
from typing import Any, List, Optional

try:
    from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy.orm import sessionmaker, Session
except ImportError:
    # 允许在未安装 sqlalchemy 时代码不报错，方便演示
    create_engine = None
    Column = Integer = String = Text = DateTime = declarative_base = sessionmaker = None

Base = declarative_base() if declarative_base else object

class TaskRecord(Base):
    """
    存储 AI Agent 执行任务的历史记录
    """
    __tablename__ = 'agent_tasks'

    id = Column(Integer, primary_key=True)
    task_description = Column(Text, nullable=False)
    status = Column(String(50))  # 'success', 'failed', 'running'
    snapshot_path = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)

class DBHandler:
    def __init__(self, database_url: str = None):
        if not database_url:
            # 默认使用本地 SQLite 方便测试，如果传入 postgresql://... 则连接 PostgreSQL
            database_url = os.getenv("DATABASE_URL", "sqlite:///./code_agent.db")
        
        if create_engine:
            self.engine = create_engine(database_url)
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            Base.metadata.create_all(bind=self.engine)
        else:
            self.engine = None

    def create_task(self, description: str) -> Optional[int]:
        if not self.engine: return None
        db = self.SessionLocal()
        try:
            task = TaskRecord(task_description=description, status='running')
            db.add(task)
            db.commit()
            db.refresh(task)
            return task.id
        finally:
            db.close()

    def update_task_status(self, task_id: int, status: str, snapshot: str = ""):
        if not self.engine: return
        db = self.SessionLocal()
        try:
            task = db.query(TaskRecord).filter(TaskRecord.id == task_id).first()
            if task:
                task.status = status
                task.snapshot_path = snapshot
                if status in ('success', 'failed'):
                    task.completed_at = datetime.utcnow()
                db.commit()
        finally:
            db.close()
