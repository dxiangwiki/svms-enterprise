# 字符串值管理系统（SVMS）- 开发者指南
> 面向二次开发/功能扩展的技术文档 | 版本：V1.0.0-enterprise

## 一、项目架构设计
### 1. 核心设计理念
本系统以「B端产品体验」为核心，将传统密码管理工具封装为企业级系统风格，核心设计原则：
- **分层解耦**：UI层、业务逻辑层、数据层分离，便于扩展
- **易用性优先**：简化二次开发门槛，保留核心可配置项
- **兼容性适配**：兼容Python 3.7+、MySQL 5.7+/8.0+

### 2. 代码结构拆解
```
svms_main.py
├── 配置区（顶部）
│   ├── MYSQL_CONFIG：数据库连接配置（核心可配置项）
│   ├── UI_STYLE：界面样式常量（字体、颜色、尺寸）
│   └── SYSTEM_CONST：系统常量（存储模式、版本号）
├── 数据层（Database类）
│   ├── __init__：初始化连接，自动创建数据库/表
│   ├── crud方法：增(create)/查(read)/改(update)/删(delete)
│   ├── batch方法：批量操作封装
│   └── export方法：数据导出逻辑
├── UI层（SVMSApp类）
│   ├── __init__：初始化界面组件、绑定事件
│   ├── widget_create：创建所有UI控件（按钮、列表、输入框）
│   ├── event_bind：绑定按钮/输入框事件处理
│   └── status_update：实时更新状态栏信息
└── 入口函数（main）
    ├── 初始化数据库连接
    ├── 启动GUI主循环
    └── 异常捕获与提示
```

### 3. 核心数据表设计
```sql
-- 自动创建的核心表结构
CREATE TABLE IF NOT EXISTS string_values (
    id INT AUTO_INCREMENT PRIMARY KEY,  -- 主键ID
    key_desc VARCHAR(255) NOT NULL,    -- Key描述（原「网站」）
    string_value TEXT NOT NULL,        -- 字符串值（原「密码」）
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- 创建时间
    update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP  -- 更新时间
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

## 二、二次开发指南
### 1. 开发环境准备
```bash
# 1. 克隆仓库
git clone https://github.com/dxiangwiki/svms-enterprise.git
cd svms-enterprise

# 2. 安装开发依赖（基础依赖+可选调试工具）
pip install pymysql python-dotenv  # python-dotenv用于环境变量管理

# 3. （可选）创建虚拟环境
python -m venv venv
# Windows激活：venv\Scripts\activate
# macOS/Linux激活：source venv/bin/activate
```

### 2. 核心扩展场景 & 实现方案
#### 场景1：添加数据加密存储
```python
# 步骤1：安装加密依赖
# pip install cryptography

# 步骤2：在配置区添加加密密钥
ENCRYPT_KEY = b'your-32-byte-encryption-key-here'  # 需32字节密钥

# 步骤3：新增加密/解密函数
from cryptography.fernet import Fernet
# 生成密钥（仅首次）：Fernet.generate_key()
cipher = Fernet(ENCRYPT_KEY)

def encrypt_data(data):
    return cipher.encrypt(data.encode()).decode()

def decrypt_data(encrypted_data):
    return cipher.decrypt(encrypted_data.encode()).decode()

# 步骤4：修改Database类的CRUD方法
# 创建/更新时加密：encrypt_data(string_value)
# 查询时解密：decrypt_data(row['string_value'])
```

#### 场景2：添加用户认证功能
```python
# 步骤1：新增用户表（在Database.__init__中添加）
def create_user_table(self):
    create_sql = """
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """
    self.cursor.execute(create_sql)
    self.conn.commit()

# 步骤2：添加密码哈希与验证
import hashlib
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed):
    return hash_password(password) == hashed

# 步骤3：新增登录界面（在SVMSApp前添加登录窗口）
```

#### 场景3：支持更多数据导出格式（Excel）
```python
# 步骤1：安装依赖
# pip install openpyxl

# 步骤2：扩展export_data方法
from openpyxl import Workbook
def export_to_excel(self, data, file_path):
    wb = Workbook()
    ws = wb.active
    ws.title = "字符串值管理数据"
    # 写入表头
    ws.append(["ID", "Key描述", "字符串值", "创建时间", "更新时间"])
    # 写入数据
    for row in data:
        ws.append([row['id'], row['key_desc'], row['string_value'], row['create_time'], row['update_time']])
    wb.save(file_path)
```

### 3. 代码规范 & 开发建议
#### 编码规范
- 遵循PEP 8规范：变量名用`snake_case`，类名用`CamelCase`
- 新增功能需添加注释：函数/类添加文档字符串（docstring）
- 关键逻辑添加单行注释，说明设计思路

#### 开发建议
1. **配置项抽离**：将`MYSQL_CONFIG`等敏感配置抽离到`.env`文件，避免硬编码
   ```python
   # 示例：使用python-dotenv
   from dotenv import load_dotenv
   import os
   load_dotenv()
   MYSQL_CONFIG = {
       "host": os.getenv("MYSQL_HOST"),
       "port": int(os.getenv("MYSQL_PORT")),
       "user": os.getenv("MYSQL_USER"),
       "password": os.getenv("MYSQL_PASSWORD"),
       "db": os.getenv("MYSQL_DB"),
       "charset": "utf8mb4"
   }
   ```
2. **异常处理增强**：为数据库操作添加更细粒度的异常捕获（连接失败、主键冲突等）
3. **日志记录**：新增日志模块，记录操作日志（便于调试/审计）
   ```python
   import logging
   logging.basicConfig(
       filename='svms_operation.log',
       level=logging.INFO,
       format='%(asctime)s - %(levelname)s - %(message)s'
   )
   # 使用：logging.info(f"新增字符串值：{key_desc}")
   ```
4. **单元测试**：为核心方法编写单元测试（使用`unittest`/`pytest`）

### 4. 版本迭代建议
| 迭代版本 | 核心优化点               | 实现难度 |
| -------- | ------------------------ | -------- |
| V1.1.0   | 数据加密存储             | 中等     |
| V1.2.0   | 用户认证（多账户）       | 中等     |
| V1.3.0   | 支持Excel导出/导入       | 简单     |
| V2.0.0   | 远程MySQL连接适配/云存储 | 较高     |

## 三、常见问题排查
### 1. 数据库连接失败
- 检查MySQL服务是否启动（`systemctl status mysqld`/`net start mysql`）
- 验证`MYSQL_CONFIG`中的host/port/user/password是否正确
- 确认MySQL用户有远程访问权限（如需）：`GRANT ALL ON svms_db.* TO 'root'@'%' IDENTIFIED BY 'password';`

### 2. UI界面显示异常
- 确认Python版本≥3.7（Tkinter兼容性问题）
- 检查系统分辨率适配（调整`UI_STYLE`中的尺寸常量）
- 修复控件布局错乱：调整`grid/pack`布局参数，添加`sticky`属性

### 3. 批量操作无响应
- 检查选中记录的ID是否正确传递（打印调试：`print(selected_ids)`）
- 验证批量SQL语句语法：`UPDATE string_values SET string_value = %s WHERE id IN (%s)`
- 确认数据库事务提交：`self.conn.commit()`

## 四、贡献指南
### 1. 贡献流程
1. Fork本仓库到个人GitHub账号
2. 创建特性分支：`git checkout -b feature/xxx`（如`feature/encrypt-storage`）
3. 提交代码：`git commit -m "feat: 新增数据加密存储功能"`
4. 推送分支：`git push origin feature/xxx`
5. 提交Pull Request（PR），描述修改内容与测试结果

### 2. 贡献规范
- 新增功能需配套更新`README.md`和本开发者指南
- 提交前确保代码可正常运行，无语法错误/运行时异常
- 核心逻辑修改需添加测试用例，确保原有功能不受影响

## 五、技术支持
- 作者GitHub：[dxiangwiki](https://github.com/dxiangwiki)
- 问题反馈：提交GitHub Issue（优先）
- 技术交流：可通过GitHub Discussion交流二次开发经验

### 总结
1. 这份开发者指南聚焦SVMS系统的二次开发与扩展，拆解了代码架构、给出核心扩展场景的实现方案；
2. 包含开发规范、版本迭代建议和问题排查方案，便于开发者快速上手扩展功能；
3. 遵循开源项目开发者文档的标准结构，兼顾实用性和可扩展性。