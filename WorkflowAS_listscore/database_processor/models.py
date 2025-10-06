"""
数据库模型定义 / Database Model Definitions
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()

class User(Base):
    """用户表 / User Table"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"<User(name='{self.name}', email='{self.email}')>"

class ScoreRecord(Base):
    """成绩记录表 / Score Record Table"""
    __tablename__ = 'score_records'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False)
    gpa = Column(Float, nullable=True)  # 大学成绩单 / University transcript
    awards_a_score = Column(Float, default=0.0)  # A类奖项得分 / A category award score
    awards_b_score = Column(Float, default=0.0)  # B类奖项得分 / B category award score
    awards_c_score = Column(Float, default=0.0)  # C类奖项得分 / C category award score
    volunteer_hours = Column(Float, default=0.0)  # 志愿服务时长 / Volunteer service hours
    other_score = Column(Float, default=0.0)     # 其他综测成绩 / Other comprehensive evaluation score
    total_score = Column(Float, default=0.0)     # 总分 / Total score
    created_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"<ScoreRecord(user_id={self.user_id}, total_score={self.total_score})>"

class AwardRecord(Base):
    """奖项记录表 / Award Record Table"""
    __tablename__ = 'award_records'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False)
    award_name = Column(String(255), nullable=False)
    award_category = Column(String(10), nullable=False)  # A, B, C
    score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"<AwardRecord(user_id={self.user_id}, award_name='{self.award_name}', category='{self.award_category}')>"

class VolunteerRecord(Base):
    """志愿服务记录表 / Volunteer Service Record Table"""
    __tablename__ = 'volunteer_records'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False)
    activity_name = Column(String(255), nullable=False)
    hours = Column(Float, nullable=False)
    proof_document = Column(Text, nullable=True)  # 志愿证明文件路径 / Volunteer proof document path
    created_at = Column(DateTime, default=datetime.now)
    
    def __repr__(self):
        return f"<VolunteerRecord(user_id={self.user_id}, hours={self.hours})>"

# 数据库连接和会话创建 / Database connection and session creation
def get_database_session(db_url=None):
    """
    获取数据库会话 / Get database session
    """
    if db_url is None:
        # 默认使用SQLite数据库进行测试 / Default to SQLite database for testing
        db_url = "sqlite:///./score_system.db"
    
    engine = create_engine(db_url, echo=True)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return Session()