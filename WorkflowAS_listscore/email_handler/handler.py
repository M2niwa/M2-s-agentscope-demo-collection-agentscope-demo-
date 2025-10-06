"""
邮件处理器 / Email Handler
负责接收邮件、解析附件、发送邮件等功能 / Responsible for receiving emails, parsing attachments, sending emails and other functions
"""
import imaplib
import smtplib
import email
import email.header
import email.message
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from typing import Optional
import os
import os
from typing import List, Dict, Optional, Tuple
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class EmailHandler:
    """邮件处理器 / Email Handler"""
    
    def __init__(self, config: Dict):
        """
        初始化邮件处理器 / Initialize Email Handler
        
        Args:
            config: 邮箱配置字典 / Email configuration dictionary
        """
        self.receiver_config = config.get('receiver', {})
        self.sender_config = config.get('sender', {})
    
    def connect_to_mailbox(self) -> imaplib.IMAP4_SSL:
        """
        连接到邮件服务器 / Connect to email server
        
        Returns:
            imaplib.IMAP4_SSL: 邮件服务器连接对象 / Email server connection object
        """
        host = self.receiver_config.get('host')
        port = self.receiver_config.get('port', 993)
        username = self.receiver_config.get('username')
        password = self.receiver_config.get('password')
        
        mail = imaplib.IMAP4_SSL(host, port)
        mail.login(username, password)
        return mail
    
    def fetch_unread_emails(self) -> List[Tuple[int, email.message.Message]]:
        """
        获取未读邮件 / Fetch unread emails
        
        Returns:
            List[Tuple[int, email.message.Message]]: 邮件ID和邮件对象的元组列表 / List of tuples containing email ID and email message objects
        """
        try:
            mail = self.connect_to_mailbox()
            mail.select('inbox')
            
            # 搜索未读邮件 / Search for unread emails
            status, messages = mail.search(None, 'UNSEEN')
            if status != 'OK':
                logger.error("搜索未读邮件失败 / Failed to search for unread emails")
                return []
            
            email_ids = messages[0].split()
            emails = []
            
            for email_id in email_ids:
                # 获取邮件 / Fetch email
                status, msg_data = mail.fetch(email_id, '(RFC822)')
                if status == 'OK' and msg_data:
                    # 处理邮件数据 / Process email data
                    for response_part in msg_data:
                        if isinstance(response_part, tuple):
                            msg = email.message_from_bytes(response_part[1])
                            emails.append((int(email_id), msg))
                            break
            
            mail.close()
            mail.logout()
            return emails
        except Exception as e:
            logger.error(f"获取未读邮件时出错: {e} / Error fetching unread emails: {e}")
            return []
    
    def parse_email_attachments(self, msg: email.message.Message) -> List[Dict[str, str]]:
        """
        解析邮件附件 / Parse email attachments
        
        Args:
            msg: 邮件对象 / Email message object
            
        Returns:
            List[Dict[str, str]]: 附件信息列表，包含文件名和文件路径 / List of attachment information including filename and file path
        """
        attachments = []
        
        # 创建临时目录存储附件 / Create temporary directory to store attachments
        temp_dir = Path("temp_attachments")
        temp_dir.mkdir(exist_ok=True)
        
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_disposition() == 'attachment':
                    filename = part.get_filename()
                    if filename:
                        # 解码文件名 / Decode filename
                        filename = email.header.decode_header(filename)[0][0]
                        if isinstance(filename, bytes):
                            filename = filename.decode()
                        
                        # 保存附件 / Save attachment
                        filepath = temp_dir / filename
                        payload = part.get_payload(decode=True)
                        if payload and isinstance(payload, (bytes, bytearray)):
                            with open(filepath, 'wb') as f:
                                f.write(payload)
                        
                        attachments.append({
                            'filename': filename,
                            'filepath': str(filepath),
                            'sender': msg['From']
                        })
                        logger.info(f"保存附件: {filename} / Saved attachment: {filename}")
        
        return attachments
    
    def send_email_with_attachment(self, to_email: str, subject: str, body: str, attachment_path: Optional[str] = None):
        """
        发送带附件的邮件 / Send email with attachment
        
        Args:
            to_email: 收件人邮箱 / Recipient email
            subject: 邮件主题 / Email subject
            body: 邮件正文 / Email body
            attachment_path: 附件路径 / Attachment path
        """
        try:
            # 创建邮件对象 / Create email message object
            msg = MIMEMultipart()
            msg['From'] = self.sender_config.get('username')
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # 添加邮件正文 / Add email body
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            # 添加附件 / Add attachment
            if attachment_path and os.path.exists(attachment_path):
                with open(attachment_path, "rb") as attachment:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(attachment.read())
                
                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename= {os.path.basename(attachment_path)}'
                )
                msg.attach(part)
            
            # 连接SMTP服务器并发送邮件 / Connect to SMTP server and send email
            server = smtplib.SMTP(self.sender_config.get('host'), self.sender_config.get('port'))
            if self.sender_config.get('ssl', False):
                server.starttls()
            server.login(self.sender_config.get('username'), self.sender_config.get('password'))
            text = msg.as_string()
            server.sendmail(self.sender_config.get('username'), to_email, text)
            server.quit()
            
            logger.info(f"邮件已发送至 {to_email} / Email sent to {to_email}")
        except Exception as e:
            logger.error(f"发送邮件时出错: {e} / Error sending email: {e}")

# 示例用法 / Example usage
if __name__ == "__main__":
    # 示例配置 / Example configuration
    config = {
        "receiver": {
            "host": "imap.example.com",
            "port": 993,
            "username": "your_email@example.com",
            "password": "your_password",
            "ssl": True
        },
        "sender": {
            "host": "smtp.example.com",
            "port": 587,
            "username": "your_email@example.com",
            "password": "your_password",
            "ssl": True
        }
    }
    
    # 创建邮件处理器 / Create email handler
    email_handler = EmailHandler(config)
    
    # 获取未读邮件 / Fetch unread emails
    unread_emails = email_handler.fetch_unread_emails()
    print(f"找到 {len(unread_emails)} 封未读邮件 / Found {len(unread_emails)} unread emails")