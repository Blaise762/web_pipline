# 数据管道平台

一个基于FastAPI和Streamlit的数据处理平台，支持Excel/CSV文件导入和数据库报表生成。

## 功能特点

- **文件导入**：支持上传Excel(.xlsx)和CSV(.csv)文件
- **数据库集成**：自动将文件数据导入MySQL数据库
- **数据报表**：通过Streamlit生成交互式图表和数据报表

## 技术栈

- **后端**：FastAPI + Python
- **前端**：Streamlit
- **数据库**：MySQL
- **数据处理**：Pandas
- **可视化**：Plotly

## 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd web_pipline
```

### 2. 安装依赖

```bash
pip3 install -r requirements.txt
```

### 3. 配置数据库

1. 确保本地已安装MySQL数据库
2. 创建数据库：
   ```sql
   CREATE DATABASE web_pipeline;
   ```
3. 修改.env文件，配置数据库连接信息：
   ```
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=web_pipeline
   ```

## 运行应用

### 1. 启动FastAPI后端服务

```bash
cd backend
uvicorn main:app --reload
```

后端服务将运行在 http://localhost:8000

### 2. 启动Streamlit前端应用

在新的终端窗口中：

```bash
streamlit run app.py
```

前端应用将运行在 http://localhost:8501

## 使用说明

### 文件导入

1. 在Streamlit应用中选择"文件导入"功能
2. 上传Excel或CSV文件
3. 预览文件内容
4. 点击"上传并导入数据库"按钮
5. 系统将自动创建表并导入数据

### 数据报表

1. 在Streamlit应用中选择"数据报表"功能
2. 选择要查看的数据库表
3. 查看表数据
4. 选择图表类型和数据字段
5. 点击"生成图表"按钮查看可视化报表

## API文档

后端服务提供以下API接口：

- `POST /upload/` - 上传文件并导入数据库
- `GET /tables/` - 获取数据库中的所有表
- `GET /table/{table_name}` - 获取指定表的数据

完整的API文档可在 http://localhost:8000/docs 查看

## 项目结构

```
web_pipeline/
├── backend/             # FastAPI后端代码
│   └── main.py         # 主应用入口
├── utils/              # 工具类
│   └── database.py     # 数据库操作类
├── uploads/            # 上传文件存储目录
├── app.py              # Streamlit前端应用
├── requirements.txt    # 项目依赖
├── .env                # 环境变量配置
└── README.md           # 项目说明文档
```

## 注意事项

1. 确保MySQL数据库已启动
2. 上传的文件大小建议不超过10MB
3. 数据库表名自动使用文件名（去除扩展名）
4. 所有字段类型默认为VARCHAR(255)

## 故障排除

- **数据库连接错误**：检查.env文件中的数据库配置是否正确
- **文件上传失败**：确保文件格式正确（.xlsx或.csv）
- **报表生成错误**：确保选择的字段有合适的数据类型
