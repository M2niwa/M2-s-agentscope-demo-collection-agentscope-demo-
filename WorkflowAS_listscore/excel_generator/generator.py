"""
Excel生成器 / Excel Generator
负责将数据库中的数据生成Excel表格 / Responsible for generating Excel tables from database data
"""
import pandas as pd
from database_processor.models import User, ScoreRecord, AwardRecord, VolunteerRecord
from database_processor.processor import DatabaseProcessor
from typing import List, Dict
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class ExcelGenerator:
    """Excel生成器 / Excel Generator"""
    
    def __init__(self, db_processor: DatabaseProcessor):
        """
        初始化Excel生成器 / Initialize Excel Generator
        
        Args:
            db_processor: 数据库处理器实例 / Database processor instance
        """
        self.db_processor = db_processor
    
    def generate_score_summary_excel(self, user_id: int, output_path: str) -> str:
        """
        生成用户成绩汇总Excel表格 / Generate user score summary Excel table
        
        Args:
            user_id: 用户ID / User ID
            output_path: 输出文件路径 / Output file path
            
        Returns:
            str: 生成的Excel文件路径 / Generated Excel file path
        """
        # 获取用户信息 / Get user information
        user = self.db_processor.session.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError(f"未找到用户ID为 {user_id} 的用户 / User with ID {user_id} not found")
        
        # 获取用户成绩记录 / Get user score records
        score_record = self.db_processor.get_user_scores(user_id)
        if not score_record:
            raise ValueError(f"用户 {user_id} 没有成绩记录 / User {user_id} has no score records")
        
        # 获取用户奖项记录 / Get user award records
        award_records = self.db_processor.get_user_awards(user_id)
        
        # 获取用户志愿服务记录 / Get user volunteer service records
        volunteer_records = self.db_processor.get_user_volunteer_records(user_id)
        
        # 创建Excel写入器 / Create Excel writer
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            # 1. 基本信息表 / Basic information sheet
            basic_info = pd.DataFrame([{
                '姓名': user.name,
                '邮箱': user.email,
                'GPA': score_record.gpa,
                '总分': score_record.total_score,
                '创建时间': score_record.created_at
            }])
            basic_info.to_excel(writer, sheet_name='基本信息', index=False)
            
            # 2. 成绩详情表 / Score details sheet
            score_details = pd.DataFrame([{
                'GPA': score_record.gpa,
                'A类奖项得分': score_record.awards_a_score,
                'B类奖项得分': score_record.awards_b_score,
                'C类奖项得分': score_record.awards_c_score,
                '志愿服务时长': score_record.volunteer_hours,
                '其他成绩': score_record.other_score,
                '总分': score_record.total_score
            }])
            score_details.to_excel(writer, sheet_name='成绩详情', index=False)
            
            # 3. 奖项记录表 / Award records sheet
            if award_records:
                awards_data = [{
                    '奖项名称': record.award_name,
                    '奖项类别': record.award_category,
                    '得分': record.score,
                    '创建时间': record.created_at
                } for record in award_records]
                awards_df = pd.DataFrame(awards_data)
                awards_df.to_excel(writer, sheet_name='奖项记录', index=False)
            
            # 4. 志愿服务记录表 / Volunteer service records sheet
            if volunteer_records:
                volunteer_data = [{
                    '活动名称': record.activity_name,
                    '服务时长': record.hours,
                    '创建时间': record.created_at
                } for record in volunteer_records]
                volunteer_df = pd.DataFrame(volunteer_data)
                volunteer_df.to_excel(writer, sheet_name='志愿服务', index=False)
        
        logger.info(f"生成用户 {user_id} 的成绩汇总Excel: {output_path} / Generated score summary Excel for user {user_id}: {output_path}")
        return output_path
    
    def generate_weighted_scores_excel(self, user_ids: List[int], weighting_methods: Dict[str, Dict[str, float]], output_path: str) -> str:
        """
        生成不同加权方式下的成绩对比Excel表格 / Generate score comparison Excel table under different weighting methods
        
        Args:
            user_ids: 用户ID列表 / User ID list
            weighting_methods: 加权方式配置 / Weighting method configuration
            output_path: 输出文件路径 / Output file path
            
        Returns:
            str: 生成的Excel文件路径 / Generated Excel file path
        """
        # 收集所有用户的数据 / Collect data for all users
        all_users_data = []
        
        for user_id in user_ids:
            # 获取用户信息 / Get user information
            user = self.db_processor.session.query(User).filter(User.id == user_id).first()
            if not user:
                continue
            
            # 获取用户成绩记录 / Get user score records
            score_record = self.db_processor.get_user_scores(user_id)
            if not score_record:
                continue
            
            # 为每种加权方式计算得分 / Calculate scores for each weighting method
            user_data = {
                '用户ID': user_id,
                '姓名': user.name,
                '邮箱': user.email,
                'GPA': score_record.gpa or 0
            }
            
            # 获取奖项记录 / Get award records
            award_records = self.db_processor.get_user_awards(user_id)
            awards_a_score = sum(record.score for record in award_records if record.award_category == 'A')
            awards_b_score = sum(record.score for record in award_records if record.award_category == 'B')
            awards_c_score = sum(record.score for record in award_records if record.award_category == 'C')
            
            # 获取志愿服务时长 / Get volunteer service hours
            volunteer_records = self.db_processor.get_user_volunteer_records(user_id)
            volunteer_hours = sum(record.hours for record in volunteer_records)
            
            # 为每种加权方式计算总分 / Calculate total score for each weighting method
            for method_name, weights in weighting_methods.items():
                total_score = (
                    (score_record.gpa or 0) * weights.get('gpa', 0) +
                    awards_a_score * weights.get('awards_A', 0) +
                    awards_b_score * weights.get('awards_B', 0) +
                    awards_c_score * weights.get('awards_C', 0) +
                    volunteer_hours * weights.get('volunteer', 0) +
                    (score_record.other_score or 0) * weights.get('other', 0)
                )
                user_data[f'{method_name}_总分'] = total_score
            
            all_users_data.append(user_data)
        
        # 创建DataFrame并保存到Excel / Create DataFrame and save to Excel
        df = pd.DataFrame(all_users_data)
        df.to_excel(output_path, index=False)
        
        logger.info(f"生成加权成绩对比Excel: {output_path} / Generated weighted score comparison Excel: {output_path}")
        return output_path

# 示例用法 / Example usage
if __name__ == "__main__":
    # 创建数据库处理器 / Create database processor
    db_processor = DatabaseProcessor()
    
    # 创建Excel生成器 / Create Excel generator
    excel_generator = ExcelGenerator(db_processor)
    
    # 生成某个用户的Excel报告 / Generate Excel report for a user
    # excel_generator.generate_score_summary_excel(user_id=1, output_path="user_score_report.xlsx")