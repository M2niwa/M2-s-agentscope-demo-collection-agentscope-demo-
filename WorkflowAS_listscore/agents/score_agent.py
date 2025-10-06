"""
主Agent模块 / Main Agent Module
整合邮件处理、数据库处理和Excel生成功能 / Integrate email processing, database processing, and Excel generation functionality
"""
import yaml
import os
import logging
from typing import Dict, List
from pathlib import Path
import pytesseract
from PIL import Image
import cv2
import numpy as np

from agentscope.agent import AgentBase
from agentscope.message import Msg

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from email_handler.handler import EmailHandler
from database_processor.processor import DatabaseProcessor
from excel_generator.generator import ExcelGenerator
from database_processor.models import User

# 配置日志 / Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ScoreManagementAgent(AgentBase):
    """成绩管理Agent / Score Management Agent"""
    
    def __init__(self, name: str, config_path: str = "config/config.yaml"):
        """
        初始化成绩管理Agent / Initialize Score Management Agent
        
        Args:
            name: Agent名称 / Agent name
            config_path: 配置文件路径 / Configuration file path
        """
        super().__init__()
        self.name = name
        
        # 加载配置 / Load configuration
        self.config = self._load_config(config_path)
        
        # 初始化组件 / Initialize components
        self.email_handler = EmailHandler(self.config.get('email', {}))
        self.db_processor = DatabaseProcessor()
        self.excel_generator = ExcelGenerator(self.db_processor)
        
        # 获取奖项分类配置 / Get award category configuration
        self.award_categories = self.config.get('award_categories', {})
        
        # 获取加权方式配置 / Get weighting method configuration
        self.weighting_methods = self.config.get('weighting_methods', {})
        
        logger.info(f"成绩管理Agent '{name}' 初始化完成 / Score Management Agent '{name}' initialized successfully")
    
    def _load_config(self, config_path: str) -> Dict:
        """
        加载配置文件 / Load configuration file
        
        Args:
            config_path: 配置文件路径 / Configuration file path
            
        Returns:
            Dict: 配置字典 / Configuration dictionary
        """
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def _classify_award(self, award_name: str) -> str:
        """
        对奖项进行分类 / Classify awards
        
        Args:
            award_name: 奖项名称 / Award name
            
        Returns:
            str: 奖项类别 (A/B/C) / Award category (A/B/C)
        """
        # 检查是否在预定义的类别中 / Check if in predefined categories
        for category, awards in self.award_categories.items():
            if award_name in awards:
                return category
        
        # 默认归为C类 / Default to category C
        return 'C'
    
    def _process_attachments(self, attachments: List[Dict[str, str]]):
        """
        处理邮件附件 / Process email attachments
        
        Args:
            attachments: 附件信息列表 / Attachment information list
        """
        for attachment in attachments:
            filename = attachment['filename']
            filepath = attachment['filepath']
            sender = attachment['sender']
            
            # 解析发件人邮箱 / Parse sender email
            sender_email = sender.split('<')[-1].rstrip('>') if '<' in sender else sender
            
            # 获取或创建用户 / Get or create user
            user = self.db_processor.get_or_create_user(sender_email, "未知用户")
            
            # 根据文件名或扩展名判断附件类型并处理 / Determine attachment type by filename or extension and process
            file_extension = Path(filepath).suffix.lower()
            
            if '成绩单' in filename or file_extension in ['.pdf', '.doc', '.docx', '.txt']:
                # 处理成绩单 / Process transcript
                gpa = self._extract_gpa_from_file(filepath, file_extension)
                self.db_processor.save_gpa_score(user.id, gpa)
                logger.info(f"处理成绩单: {filename}, GPA: {gpa} / Processed transcript: {filename}, GPA: {gpa}")
                
            elif '奖项' in filename or '证书' in filename or file_extension in ['.jpg', '.jpeg', '.png', '.bmp']:
                # 处理奖项证书（包括图像形式的证书） / Process award certificates (including image-based certificates)
                award_info = self._extract_award_info_from_file(filepath, file_extension)
                for award_name in award_info:
                    category = self._classify_award(award_name)
                    # 简化评分，实际应用中可以根据奖项重要性设置不同分数 / Simplified scoring, in actual applications different scores can be set based on award importance
                    score = 10.0 if category == 'A' else (5.0 if category == 'B' else 2.0)
                    self.db_processor.save_award_record(user.id, award_name, category, score)
                    logger.info(f"处理奖项: {award_name}, 类别: {category} / Processed award: {award_name}, Category: {category}")
                    
            elif '志愿' in filename or file_extension in ['.pdf', '.doc', '.docx', '.txt']:
                # 处理志愿证明 / Process volunteer proof
                volunteer_info = self._extract_volunteer_info_from_file(filepath, file_extension)
                for activity, hours in volunteer_info:
                    self.db_processor.save_volunteer_record(user.id, activity, hours, filepath)
                    logger.info(f"处理志愿服务: {activity}, 时长: {hours}小时 / Processed volunteer service: {activity}, Duration: {hours} hours")
                    
            elif '综测' in filename or file_extension in ['.pdf', '.doc', '.docx', '.txt']:
                # 处理其他综测成绩证明 / Process other comprehensive evaluation score proof
                score = self._extract_other_score_from_file(filepath, file_extension)
                self.db_processor.save_other_score(user.id, score)
                logger.info(f"处理其他综测成绩: {filename}, 得分: {score} / Processed other comprehensive evaluation score: {filename}, Score: {score}")
    
    def _preprocess_image(self, image_path: str) -> np.ndarray:
        """
        预处理图像以提高OCR识别准确率 / Preprocess image to improve OCR recognition accuracy
        
        Args:
            image_path: 图像文件路径 / Image file path
            
        Returns:
            np.ndarray: 处理后的图像 / Processed image
        """
        # 读取图像 / Read image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"无法读取图像文件: {image_path} / Cannot read image file: {image_path}")
        
        # 转换为灰度图 / Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 应用高斯模糊减少噪声 / Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # 应用阈值二值化 / Apply threshold binarization
        _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # 形态学操作去除噪声 / Morphological operations to remove noise
        kernel = np.ones((1, 1), np.uint8)
        processed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        return processed
    
    def _extract_text_from_image(self, image_path: str) -> str:
        """
        从图像中提取文本 / Extract text from image
        
        Args:
            image_path: 图像文件路径 / Image file path
            
        Returns:
            str: 提取的文本 / Extracted text
        """
        try:
            # 预处理图像 / Preprocess image
            processed_image = self._preprocess_image(image_path)
            
            # 保存处理后的图像用于调试 / Save processed image for debugging
            temp_path = image_path.replace(Path(image_path).suffix, '_processed.png')
            cv2.imwrite(temp_path, processed_image)
            
            # 使用pytesseract进行OCR识别 / Use pytesseract for OCR recognition
            text = pytesseract.image_to_string(processed_image, lang='chi_sim+eng')
            return text
        except Exception as e:
            logger.error(f"从图像 {image_path} 提取文本时出错: {e} / Error extracting text from image {image_path}: {e}")
            # 如果预处理失败，尝试直接从原图提取 / If preprocessing fails, try extracting directly from original image
            try:
                image = Image.open(image_path)
                text = pytesseract.image_to_string(image, lang='chi_sim+eng')
                return text
            except Exception as e2:
                logger.error(f"直接从图像 {image_path} 提取文本也失败: {e2} / Direct text extraction from image {image_path} also failed: {e2}")
                return ""
    
    def _extract_gpa_from_file(self, filepath: str, file_extension: str) -> float:
        """
        从文件中提取GPA成绩 / Extract GPA score from file
        
        Args:
            filepath: 文件路径 / File path
            file_extension: 文件扩展名 / File extension
            
        Returns:
            float: GPA成绩 / GPA score
        """
        if file_extension in ['.jpg', '.jpeg', '.png', '.bmp']:
            # 处理图像文件 / Process image file
            text = self._extract_text_from_image(filepath)
            # 简单的GPA提取逻辑（实际应用中需要更复杂的文本解析） / Simple GPA extraction logic (more complex text parsing needed in actual applications)
            # 这里只是示例，实际应用中需要根据具体格式进行解析 / This is just an example, actual applications need to parse according to specific formats
            import re
            gpa_matches = re.findall(r'GPA[：:]\s*([\d.]+)', text)
            if gpa_matches:
                return float(gpa_matches[0])
            # 查找其他可能的GPA表示方式 / Look for other possible GPA representations
            gpa_matches = re.findall(r'([\d.]+)/4\.0', text)
            if gpa_matches:
                return float(gpa_matches[0])
            return 3.5  # 默认值 / Default value
        else:
            # 处理文本文件（简化实现） / Process text file (simplified implementation)
            # 这里应该根据实际文件格式解析GPA / GPA should be parsed according to actual file format here
            return 3.5
    
    def _extract_award_info_from_file(self, filepath: str, file_extension: str) -> List[str]:
        """
        从文件中提取奖项信息 / Extract award information from file
        
        Args:
            filepath: 文件路径 / File path
            file_extension: 文件扩展名 / File extension
            
        Returns:
            List[str]: 奖项名称列表 / Award name list
        """
        if file_extension in ['.jpg', '.jpeg', '.png', '.bmp']:
            # 处理图像文件 / Process image file
            text = self._extract_text_from_image(filepath)
            # 简单的奖项提取逻辑（实际应用中需要更复杂的文本解析） / Simple award extraction logic (more complex text parsing needed in actual applications)
            award_keywords = ['奖', '证书', '荣誉', '优秀']
            awards = []
            lines = text.split('\n')
            for line in lines:
                for keyword in award_keywords:
                    if keyword in line and len(line.strip()) > 5:
                        # 简单过滤，提取可能的奖项名称 / Simple filtering, extract possible award names
                        award_name = line.strip()
                        if award_name not in awards:
                            awards.append(award_name)
            # 如果没有提取到，返回默认值 / If no awards extracted, return default values
            if not awards:
                awards = ["校级一等奖", "优秀学生干部"]
            return awards
        else:
            # 处理文本文件（简化实现） / Process text file (simplified implementation)
            return ["校级一等奖", "优秀学生干部"]
    
    def _extract_volunteer_info_from_file(self, filepath: str, file_extension: str) -> List[tuple]:
        """
        从文件中提取志愿服务信息 / Extract volunteer service information from file
        
        Args:
            filepath: 文件路径 / File path
            file_extension: 文件扩展名 / File extension
            
        Returns:
            List[tuple]: (活动名称, 服务时长)元组列表 / (Activity name, service duration) tuple list
        """
        if file_extension in ['.jpg', '.jpeg', '.png', '.bmp']:
            # 处理图像文件 / Process image file
            text = self._extract_text_from_image(filepath)
            # 简单的志愿服务信息提取逻辑 / Simple volunteer service information extraction logic
            import re
            # 查找活动名称和时长 / Find activity names and durations
            activity_matches = re.findall(r'(.*?)\s*[:：]?\s*([\d.]+)\s*[小时|时|H|h]', text)
            if activity_matches:
                return [(activity.strip(), float(hours)) for activity, hours in activity_matches]
            # 默认值 / Default values
            return [("社区服务", 20.0), ("环保活动", 15.0)]
        else:
            # 处理文本文件（简化实现） / Process text file (simplified implementation)
            return [("社区服务", 20.0), ("环保活动", 15.0)]
    
    def _extract_other_score_from_file(self, filepath: str, file_extension: str) -> float:
        """
        从文件中提取其他综测成绩 / Extract other comprehensive evaluation score from file
        
        Args:
            filepath: 文件路径 / File path
            file_extension: 文件扩展名 / File extension
            
        Returns:
            float: 其他成绩得分 / Other score
        """
        if file_extension in ['.jpg', '.jpeg', '.png', '.bmp']:
            # 处理图像文件 / Process image file
            text = self._extract_text_from_image(filepath)
            # 查找分数 / Find score
            import re
            score_matches = re.findall(r'[综测|综合测评].*?[:：]?\s*([\d.]+)', text)
            if score_matches:
                return float(score_matches[0])
            # 默认值 / Default value
            return 5.0
        else:
            # 处理文本文件（简化实现） / Process text file (simplified implementation)
            return 5.0
    
    def reply(self, x: Msg = None) -> Msg:
        """
        Agent回复方法 / Agent reply method
        
        Args:
            x: 输入消息 / Input message
            
        Returns:
            Msg: 回复消息 / Reply message
        """
        if x is None:
            # 定期检查邮件 / Periodically check emails
            self._check_and_process_emails()
            return Msg(name=self.name, content="已检查并处理新邮件 / Checked and processed new emails", role="assistant")
        else:
            # 处理指令 / Handle commands
            return self._handle_command(x.content)
    
    def _check_and_process_emails(self):
        """
        检查并处理新邮件 / Check and process new emails
        """
        logger.info("开始检查新邮件... / Start checking new emails...")
        
        # 获取未读邮件 / Get unread emails
        unread_emails = self.email_handler.fetch_unread_emails()
        logger.info(f"找到 {len(unread_emails)} 封未读邮件 / Found {len(unread_emails)} unread emails")
        
        # 处理每封邮件 / Process each email
        for email_id, msg in unread_emails:
            # 解析附件 / Parse attachments
            attachments = self.email_handler.parse_email_attachments(msg)
            if attachments:
                logger.info(f"邮件包含 {len(attachments)} 个附件 / Email contains {len(attachments)} attachments")
                # 处理附件 / Process attachments
                self._process_attachments(attachments)
    
    def _handle_command(self, command: str) -> Msg:
        """
        处理用户指令 / Handle user commands
        
        Args:
            command: 用户指令 / User command
            
        Returns:
            Msg: 回复消息 / Reply message
        """
        # 解析指令 / Parse command
        if command.startswith("生成报告"):
            # 提取参数 / Extract parameters
            parts = command.split()
            if len(parts) >= 3:
                method_name = parts[1]
                recipient_email = parts[2]
                
                # 获取所有用户 / Get all users
                users = self.db_processor.session.query(User).all()
                user_ids = [user.id for user in users]
                
                # 选择加权方式 / Select weighting method
                weighting_method = self.weighting_methods.get(method_name, self.weighting_methods.get('default'))
                
                # 生成Excel报告 / Generate Excel report
                output_path = f"reports/score_report_{method_name}.xlsx"
                Path("reports").mkdir(exist_ok=True)
                self.excel_generator.generate_weighted_scores_excel(user_ids, {method_name: weighting_method}, output_path)
                
                # 发送邮件 / Send email
                subject = f"成绩报告 - {method_name}"
                body = f"您好，这是按照{method_name}加权方式生成的成绩报告，请查收附件。 / Hello, this is the score report generated according to the {method_name} weighting method, please check the attachment."
                self.email_handler.send_email_with_attachment(recipient_email, subject, body, output_path)
                
                return Msg(name=self.name, content=f"已生成并发送{method_name}加权方式的成绩报告至{recipient_email} / Generated and sent score report with {method_name} weighting method to {recipient_email}", role="assistant")
            else:
                return Msg(name=self.name, content="指令格式错误，请使用: 生成报告 [加权方式] [收件人邮箱] / Incorrect command format, please use: 生成报告 [weighting method] [recipient email]", role="assistant")
        else:
            return Msg(name=self.name, content="未知指令，请使用: 生成报告 [加权方式] [收件人邮箱] / Unknown command, please use: 生成报告 [weighting method] [recipient email]", role="assistant")

# 示例用法 / Example usage
if __name__ == "__main__":
    # 创建Agent / Create Agent
    agent = ScoreManagementAgent(name="ScoreManager")
    
    # 运行Agent / Run Agent
    while True:
        try:
            # 检查邮件 / Check emails
            response = agent.reply()
            print(response.content)
            
            # 等待用户指令 / Wait for user command
            user_input = input("请输入指令 (或输入 'exit' 退出): / Please enter command (or type 'exit' to quit): ")
            if user_input.lower() == 'exit':
                break
                
            # 处理用户指令 / Handle user command
            user_msg = Msg(name="user", content=user_input, role="user")
            response = agent.reply(user_msg)
            print(response.content)
        except KeyboardInterrupt:
            print("\n程序已退出 / Program exited")
            break
        except Exception as e:
            print(f"发生错误: {e} / An error occurred: {e}")