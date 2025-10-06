# 成绩管理Agent系统 / Score Management Agent System

这是一个基于AgentScope框架的智能Agent助手，能够自动接收邮件附件并进行SQL处理，然后根据指令将数据库内容排列为合适的Excel表格发送到指定邮箱。
This is an intelligent Agent assistant based on the AgentScope framework that can automatically receive email attachments, perform SQL processing, and then arrange the database content into appropriate Excel tables to send to the specified email address according to instructions.

## 功能特性 / Features

1. **自动接收邮件附件 / Automatic Email Attachment Reception**：
   - 大学成绩单 / University transcripts
   - 获奖证书或证明（按A/B/C类分类，支持图像形式的证书） / Award certificates or proofs (classified as A/B/C categories, supporting image-based certificates)
   - 志愿证明 / Volunteer proofs
   - 其他综测成绩证明 / Other comprehensive evaluation score proofs

2. **智能数据处理 / Intelligent Data Processing**：
   - 自动解析附件内容（支持文本和图像） / Automatically parse attachment content (supporting text and images)
   - 将内容加权总和为一个总分 / Weight and sum the content into a total score
   - 在数据库中记录在发送者的名下 / Record in the database under the sender's name

3. **灵活的Excel生成 / Flexible Excel Generation**：
   - 根据不同加权方式生成Excel表格 / Generate Excel tables based on different weighting methods
   - 支持自定义配置 / Support custom configuration

4. **可配置性 / Configurability**：
   - 邮箱配置 / Email configuration
   - 加权方式配置 / Weighting method configuration
   - 奖项分类配置 / Award category configuration

## 系统架构 / System Architecture

```
├── agents/                 # Agent模块 / Agent module
│   └── score_agent.py      # 主Agent实现 / Main Agent implementation
├── config/                 # 配置文件 / Configuration files
│   └── config.yaml         # 系统配置 / System configuration
├── database_processor/     # 数据库处理模块 / Database processing module
│   ├── models.py           # 数据库模型 / Database models
│   └── processor.py        # 数据库处理器 / Database processor
├── email_handler/          # 邮件处理模块 / Email handling module
│   └── handler.py          # 邮件处理器 / Email handler
├── excel_generator/        # Excel生成模块 / Excel generation module
│   └── generator.py        # Excel生成器 / Excel generator
├── reports/                # 生成的报告目录 / Generated reports directory
├── temp_attachments/       # 临时附件目录 / Temporary attachments directory
├── main.py                 # 主程序入口 / Main program entry point
├── requirements.txt        # 依赖列表 / Dependencies list
└── README.md              # 说明文档 / Documentation
```

## 安装依赖 / Installation Dependencies

1. **安装Python依赖包 / Install Python Dependencies**：
   ```bash
   pip install -r requirements.txt
   ```

2. **安装Tesseract OCR引擎 / Install Tesseract OCR Engine**（用于处理图像形式的证书） / (for processing image-based certificates)：
   
   **Windows系统 / Windows System**：
   - 访问 [Tesseract下载页面](https://github.com/UB-Mannheim/tesseract/wiki) / Visit [Tesseract download page](https://github.com/UB-Mannheim/tesseract/wiki)
   - 下载适用于Windows的安装包 / Download the installer for Windows
   - 运行安装程序 / Run the installer
   - 确保将Tesseract添加到系统PATH环境变量中 / Ensure Tesseract is added to the system PATH environment variable
   
   **Linux系统 / Linux System**：
   ```bash
   # Ubuntu/Debian
   sudo apt-get install tesseract-ocr
   sudo apt-get install libtesseract-dev
   
   # CentOS/RHEL
   sudo yum install tesseract
   sudo yum install tesseract-devel
   
   # Fedora
   sudo dnf install tesseract
   sudo dnf install tesseract-devel
   ```
   
   **macOS系统 / macOS System**：
   ```bash
   brew install tesseract
   ```

3. **安装中文语言包 / Install Chinese Language Pack**（可选，用于识别中文文本） / (optional, for recognizing Chinese text)：
   - 下载中文语言包 [chi_sim.traineddata](https://github.com/tesseract-ocr/tessdata) / Download Chinese language pack [chi_sim.traineddata](https://github.com/tesseract-ocr/tessdata)
   - 将语言包文件复制到Tesseract的`tessdata`目录中 / Copy the language pack file to Tesseract's `tessdata` directory

## 配置说明 / Configuration Instructions

在 `config/config.yaml` 文件中配置以下信息：
Configure the following information in the `config/config.yaml` file:

1. **邮箱配置 / Email Configuration**：
   - 接收邮件的邮箱配置（IMAP） / Email configuration for receiving mails (IMAP)
   - 发送邮件的邮箱配置（SMTP） / Email configuration for sending mails (SMTP)

2. **数据库配置 / Database Configuration**：
   - 数据库连接信息 / Database connection information

3. **奖项分类配置 / Award Category Configuration**：
   - A类奖项列表 / A category award list
   - B类奖项列表 / B category award list
   - C类奖项列表（默认类别） / C category award list (default category)

4. **加权方式配置 / Weighting Method Configuration**：
   - 不同的加权计算方式 / Different weighting calculation methods

## 使用方法 / Usage

1. **启动系统 / Start the System**：
   ```bash
   python main.py
   ```

2. **系统将自动 / The system will automatically**：
   - 定期检查邮箱中的新邮件 / Periodically check for new emails in the mailbox
   - 解析附件内容（支持图像和文本格式） / Parse attachment content (supporting image and text formats)
   - 存储到数据库 / Store in the database
   - 计算加权总分 / Calculate weighted total score

3. **发送指令生成报告 / Send Command to Generate Report**：
   ```
   生成报告 [加权方式] [收件人邮箱] / Generate report [weighting method] [recipient email]
   ```

## 数据库结构 / Database Structure

系统使用以下数据表：
The system uses the following data tables:

1. **users**：用户表 / User table
   - id：用户ID / User ID
   - email：用户邮箱 / User email
   - name：用户姓名 / User name
   - created_at：创建时间 / Creation time

2. **score_records**：成绩记录表 / Score record table
   - id：记录ID / Record ID
   - user_id：用户ID / User ID
   - gpa：GPA成绩 / GPA score
   - awards_a_score：A类奖项得分 / A category award score
   - awards_b_score：B类奖项得分 / B category award score
   - awards_c_score：C类奖项得分 / C category award score
   - volunteer_hours：志愿服务时长 / Volunteer service hours
   - other_score：其他综测成绩 / Other comprehensive evaluation score
   - total_score：总分 / Total score
   - created_at：创建时间 / Creation time

3. **award_records**：奖项记录表 / Award record table
   - id：记录ID / Record ID
   - user_id：用户ID / User ID
   - award_name：奖项名称 / Award name
   - award_category：奖项类别（A/B/C） / Award category (A/B/C)
   - score：奖项得分 / Award score
   - created_at：创建时间 / Creation time

4. **volunteer_records**：志愿服务记录表 / Volunteer service record table
   - id：记录ID / Record ID
   - user_id：用户ID / User ID
   - activity_name：活动名称 / Activity name
   - hours：服务时长 / Service hours
   - proof_document：证明文件路径 / Proof document path
   - created_at：创建时间 / Creation time

## 图像处理功能 / Image Processing Functionality

系统现在支持处理图像形式的奖项证书，通过以下技术实现：
The system now supports processing image-based award certificates through the following technologies:

1. **OCR识别 / OCR Recognition**：使用Tesseract OCR引擎从图像中提取文本 / Use Tesseract OCR engine to extract text from images
2. **图像预处理 / Image Preprocessing**：通过图像处理技术提高OCR识别准确率 / Improve OCR recognition accuracy through image processing techniques
3. **智能解析 / Intelligent Parsing**：从提取的文本中识别关键信息（如奖项名称、GPA等） / Identify key information from extracted text (such as award names, GPA, etc.)

支持的图像格式包括：
Supported image formats include:
- JPEG (.jpg, .jpeg)
- PNG (.png)
- BMP (.bmp)

## 开发说明 / Development Instructions

### 扩展附件处理能力 / Extending Attachment Processing Capabilities

可以通过修改以下方法来扩展对不同类型附件的处理能力：
You can extend the processing capabilities for different types of attachments by modifying the following methods:

- `_extract_gpa_from_file()`：处理成绩单文件（支持图像和文本） / Process transcript files (supporting images and text)
- `_extract_award_info_from_file()`：处理奖项证书文件（支持图像和文本） / Process award certificate files (supporting images and text)
- `_extract_volunteer_info_from_file()`：处理志愿证明文件（支持图像和文本） / Process volunteer proof files (supporting images and text)
- `_extract_other_score_from_file()`：处理其他综测成绩文件（支持图像和文本） / Process other comprehensive evaluation score files (supporting images and text)

### 添加新的加权方式 / Adding New Weighting Methods

在 `config.yaml` 的 `weighting_methods` 部分添加新的加权方式配置。
Add new weighting method configurations in the `weighting_methods` section of `config.yaml`.

## 注意事项 / Notes

1. 确保配置文件中的邮箱信息正确 / Ensure the email information in the configuration file is correct
2. 系统会自动创建SQLite数据库文件用于存储数据 / The system will automatically create an SQLite database file for data storage
3. 附件文件会被临时存储在 `temp_attachments/` 目录中 / Attachment files will be temporarily stored in the `temp_attachments/` directory
4. 生成的Excel报告会存储在 `reports/` 目录中 / Generated Excel reports will be stored in the `reports/` directory
5. 对于图像处理，需要安装Tesseract OCR引擎（系统依赖，不是Python包） / For image processing, Tesseract OCR engine needs to be installed (system dependency, not a Python package)
6. 如果需要识别中文文本，请安装相应的语言包 / If you need to recognize Chinese text, please install the corresponding language pack