"""
主程序入口 / Main Program Entry
启动成绩管理Agent系统 / Start Score Management Agent System
"""
import sys
import os
import time
import logging

# 添加项目根目录到Python路径 / Add project root directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.score_agent import ScoreManagementAgent

# 配置日志 / Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('score_agent.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def main():
    """主函数 / Main function"""
    logger.info("启动成绩管理Agent系统 / Starting Score Management Agent System")
    
    # 创建Agent / Create Agent
    agent = ScoreManagementAgent(name="ScoreManager", config_path="config/config.yaml")
    
    # 主循环 / Main loop
    while True:
        try:
            # 检查并处理新邮件 / Check and process new emails
            logger.info("开始检查新邮件... / Start checking new emails...")
            agent.reply()
            logger.info("邮件检查完成 / Email check completed")
            
            # 等待一段时间再检查 / Wait for a while before checking again
            time.sleep(60)  # 每分钟检查一次 / Check every minute
            
        except KeyboardInterrupt:
            logger.info("用户中断程序 / User interrupted program")
            break
        except Exception as e:
            logger.error(f"发生错误: {e} / An error occurred: {e}")
            time.sleep(10)  # 出错后等待10秒再继续 / Wait 10 seconds before continuing after an error

if __name__ == "__main__":
    main()