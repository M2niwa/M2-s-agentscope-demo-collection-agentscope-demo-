"""
数据库处理器 / Database Processor
负责处理用户数据、成绩记录、奖项记录等数据库操作 / Responsible for processing user data, score records, award records and other database operations
"""
from database_processor.models import User, ScoreRecord, AwardRecord, VolunteerRecord, get_database_session
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class DatabaseProcessor:
    """数据库处理器 / Database Processor"""
    
    def __init__(self, db_url: Optional[str] = None):
        """
        初始化数据库处理器 / Initialize Database Processor
        
        Args:
            db_url: 数据库连接URL / Database connection URL
        """
        self.session = get_database_session(db_url)
    
    def get_or_create_user(self, email: str, name: str) -> User:
        """
        获取或创建用户 / Get or create user
        
        Args:
            email: 用户邮箱 / User email
            name: 用户姓名 / User name
            
        Returns:
            User: 用户对象 / User object
        """
        user = self.session.query(User).filter(User.email == email).first()
        if not user:
            user = User(email=email, name=name)
            self.session.add(user)
            self.session.commit()
            logger.info(f"创建新用户: {name} ({email}) / Created new user: {name} ({email})")
        return user
    
    def save_gpa_score(self, user_id: int, gpa: float):
        """
        保存用户GPA成绩 / Save user GPA score
        
        Args:
            user_id: 用户ID / User ID
            gpa: GPA成绩 / GPA score
        """
        # 查找用户最新的成绩记录 / Find user's latest score record
        score_record = self.session.query(ScoreRecord).filter(ScoreRecord.user_id == user_id).order_by(ScoreRecord.created_at.desc()).first()
        if not score_record:
            score_record = ScoreRecord(user_id=user_id)
            self.session.add(score_record)
        
        score_record.gpa = gpa
        self.session.commit()
        logger.info(f"保存用户 {user_id} 的GPA成绩: {gpa} / Saved GPA score {gpa} for user {user_id}")
    
    def save_award_record(self, user_id: int, award_name: str, award_category: str, score: float = 0.0):
        """
        保存奖项记录 / Save award record
        
        Args:
            user_id: 用户ID / User ID
            award_name: 奖项名称 / Award name
            award_category: 奖项类别 (A/B/C) / Award category (A/B/C)
            score: 奖项得分 / Award score
        """
        award_record = AwardRecord(
            user_id=user_id,
            award_name=award_name,
            award_category=award_category,
            score=score
        )
        self.session.add(award_record)
        self.session.commit()
        logger.info(f"保存用户 {user_id} 的奖项记录: {award_name} ({award_category}) / Saved award record for user {user_id}: {award_name} ({award_category})")
    
    def save_volunteer_record(self, user_id: int, activity_name: str, hours: float, proof_document: Optional[str] = None):
        """
        保存志愿服务记录 / Save volunteer service record
        
        Args:
            user_id: 用户ID / User ID
            activity_name: 活动名称 / Activity name
            hours: 服务时长 / Service hours
            proof_document: 证明文件路径 / Proof document path
        """
        volunteer_record = VolunteerRecord(
            user_id=user_id,
            activity_name=activity_name,
            hours=hours,
            proof_document=proof_document
        )
        self.session.add(volunteer_record)
        self.session.commit()
        logger.info(f"保存用户 {user_id} 的志愿服务记录: {activity_name} ({hours}小时) / Saved volunteer service record for user {user_id}: {activity_name} ({hours} hours)")
    
    def save_other_score(self, user_id: int, score: float):
        """
        保存其他综测成绩 / Save other comprehensive evaluation score
        
        Args:
            user_id: 用户ID / User ID
            score: 其他成绩得分 / Other score
        """
        # 查找用户最新的成绩记录 / Find user's latest score record
        score_record = self.session.query(ScoreRecord).filter(ScoreRecord.user_id == user_id).order_by(ScoreRecord.created_at.desc()).first()
        if not score_record:
            score_record = ScoreRecord(user_id=user_id)
            self.session.add(score_record)
        
        score_record.other_score = score
        self.session.commit()
        logger.info(f"保存用户 {user_id} 的其他成绩: {score} / Saved other score {score} for user {user_id}")
    
    def calculate_total_score(self, user_id: int, weighting_method: Dict[str, float]) -> float:
        """
        计算用户总分 / Calculate user total score
        
        Args:
            user_id: 用户ID / User ID
            weighting_method: 加权方式配置 / Weighting method configuration
            
        Returns:
            float: 总分 / Total score
        """
        # 获取用户最新的成绩记录 / Get user's latest score record
        score_record = self.session.query(ScoreRecord).filter(ScoreRecord.user_id == user_id).order_by(ScoreRecord.created_at.desc()).first()
        if not score_record:
            logger.warning(f"用户 {user_id} 没有找到成绩记录 / No score record found for user {user_id}")
            return 0.0
        
        # 获取用户的奖项记录 / Get user's award records
        award_records = self.session.query(AwardRecord).filter(AwardRecord.user_id == user_id).all()
        
        # 计算各类奖项得分 / Calculate scores for different award categories
        awards_a_score = sum(record.score for record in award_records if record.award_category == 'A')
        awards_b_score = sum(record.score for record in award_records if record.award_category == 'B')
        awards_c_score = sum(record.score for record in award_records if record.award_category == 'C')
        
        # 获取志愿服务时长 / Get volunteer service hours
        volunteer_records = self.session.query(VolunteerRecord).filter(VolunteerRecord.user_id == user_id).all()
        volunteer_hours = sum(record.hours for record in volunteer_records)
        
        # 应用加权计算总分 / Apply weighting to calculate total score
        total_score = (
            (score_record.gpa or 0) * weighting_method.get('gpa', 0) +
            awards_a_score * weighting_method.get('awards_A', 0) +
            awards_b_score * weighting_method.get('awards_B', 0) +
            awards_c_score * weighting_method.get('awards_C', 0) +
            volunteer_hours * weighting_method.get('volunteer', 0) +
            (score_record.other_score or 0) * weighting_method.get('other', 0)
        )
        
        # 更新总分 / Update total score
        score_record.awards_a_score = awards_a_score
        score_record.awards_b_score = awards_b_score
        score_record.awards_c_score = awards_c_score
        score_record.volunteer_hours = volunteer_hours
        score_record.total_score = total_score
        self.session.commit()
        
        logger.info(f"计算用户 {user_id} 的总分: {total_score} / Calculated total score {total_score} for user {user_id}")
        return total_score
    
    def get_user_scores(self, user_id: int) -> Optional[ScoreRecord]:
        """
        获取用户最新的成绩记录 / Get user's latest score record
        
        Args:
            user_id: 用户ID / User ID
            
        Returns:
            ScoreRecord: 成绩记录对象 / Score record object
        """
        return self.session.query(ScoreRecord).filter(ScoreRecord.user_id == user_id).order_by(ScoreRecord.created_at.desc()).first()
    
    def get_user_awards(self, user_id: int) -> List[AwardRecord]:
        """
        获取用户的所有奖项记录 / Get all award records for user
        
        Args:
            user_id: 用户ID / User ID
            
        Returns:
            List[AwardRecord]: 奖项记录列表 / Award record list
        """
        return self.session.query(AwardRecord).filter(AwardRecord.user_id == user_id).all()
    
    def get_user_volunteer_records(self, user_id: int) -> List[VolunteerRecord]:
        """
        获取用户的所有志愿服务记录 / Get all volunteer service records for user
        
        Args:
            user_id: 用户ID / User ID
            
        Returns:
            List[VolunteerRecord]: 志愿服务记录列表 / Volunteer service record list
        """
        return self.session.query(VolunteerRecord).filter(VolunteerRecord.user_id == user_id).all()