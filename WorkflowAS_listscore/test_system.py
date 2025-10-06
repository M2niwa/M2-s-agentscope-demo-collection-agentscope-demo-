"""
测试脚本
验证系统各模块的基本功能
"""
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_database_models():
    """测试数据库模型"""
    print("测试数据库模型...")
    try:
        from database_processor.models import User, ScoreRecord, AwardRecord, VolunteerRecord, get_database_session
        session = get_database_session()
        print("✓ 数据库模型导入成功")
        
        # 测试创建表
        user = User(email="test@example.com", name="测试用户")
        session.add(user)
        session.commit()
        print("✓ 数据库操作正常")
        
        # 清理测试数据
        session.delete(user)
        session.commit()
        session.close()
        print("✓ 测试完成")
    except Exception as e:
        print(f"✗ 数据库模型测试失败: {e}")

def test_database_processor():
    """测试数据库处理器"""
    print("\n测试数据库处理器...")
    try:
        from database_processor.processor import DatabaseProcessor
        db_processor = DatabaseProcessor()
        print("✓ 数据库处理器导入成功")
        
        # 测试创建用户
        user = db_processor.get_or_create_user("test@example.com", "测试用户")
        print("✓ 用户创建/获取功能正常")
        
        # 测试保存GPA
        db_processor.save_gpa_score(user.id, 3.8)
        print("✓ GPA保存功能正常")
        
        # 测试保存奖项
        db_processor.save_award_record(user.id, "优秀学生奖", "A", 10.0)
        print("✓ 奖项保存功能正常")
        
        # 测试保存志愿服务
        db_processor.save_volunteer_record(user.id, "社区服务", 20.0)
        print("✓ 志愿服务保存功能正常")
        
        # 测试计算总分
        weighting_method = {
            'gpa': 0.4,
            'awards_A': 0.3,
            'awards_B': 0.2,
            'awards_C': 0.1,
            'volunteer': 0.1
        }
        total_score = db_processor.calculate_total_score(user.id, weighting_method)
        print(f"✓ 总分计算功能正常，总分: {total_score}")
        
    except Exception as e:
        print(f"✗ 数据库处理器测试失败: {e}")

def test_email_handler():
    """测试邮件处理器"""
    print("\n测试邮件处理器...")
    try:
        from email_handler.handler import EmailHandler
        # 使用示例配置
        config = {
            "receiver": {
                "host": "imap.example.com",
                "port": 993,
                "username": "test@example.com",
                "password": "password",
                "ssl": True
            }
        }
        email_handler = EmailHandler(config)
        print("✓ 邮件处理器导入成功")
        print("✓ 邮件处理器初始化正常")
    except Exception as e:
        print(f"✗ 邮件处理器测试失败: {e}")

def test_excel_generator():
    """测试Excel生成器"""
    print("\n测试Excel生成器...")
    try:
        from excel_generator.generator import ExcelGenerator
        from database_processor.processor import DatabaseProcessor
        db_processor = DatabaseProcessor()
        excel_generator = ExcelGenerator(db_processor)
        print("✓ Excel生成器导入成功")
        print("✓ Excel生成器初始化正常")
    except Exception as e:
        print(f"✗ Excel生成器测试失败: {e}")

def test_agent():
    """测试Agent"""
    print("\n测试Agent...")
    try:
        from agents.score_agent import ScoreManagementAgent
        agent = ScoreManagementAgent(name="TestAgent", config_path="config/config.yaml")
        print("✓ Agent导入成功")
        print("✓ Agent初始化正常")
    except Exception as e:
        print(f"✗ Agent测试失败: {e}")

def main():
    """主测试函数"""
    print("开始测试成绩管理Agent系统...")
    print("=" * 50)
    
    test_database_models()
    test_database_processor()
    test_email_handler()
    test_excel_generator()
    test_agent()
    
    print("\n" + "=" * 50)
    print("测试完成！")

if __name__ == "__main__":
    main()