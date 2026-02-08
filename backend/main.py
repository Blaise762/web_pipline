from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import pandas as pd
import os
from utils.database import Database

app = FastAPI(title="Data Import API", description="Upload Excel/CSV files and import into database")

# 确保uploads目录存在
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    """Upload Excel/CSV file and import into database"""
    try:
        # 检查文件类型
        if not (file.filename.endswith('.xlsx') or file.filename.endswith('.csv')):
            raise HTTPException(status_code=400, detail="Only .xlsx and .csv file formats are supported")
        
        # 保存文件到uploads目录
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            buffer.write(await file.read())
        
        # 读取文件内容
        if file.filename.endswith('.xlsx'):
            df = pd.read_excel(file_path)
        else:
            df = pd.read_csv(file_path)
        
        # 处理数据
        df = df.fillna('')  # 将空值替换为空字符串
        columns = df.columns.tolist()
        data = [tuple(row) for row in df.values]
        
        # 导入数据库
        db = Database()
        try:
            db.connect()
            # 使用文件名作为表名（去除扩展名，将特殊字符替换为下划线）
            table_name = os.path.splitext(file.filename)[0].lower().replace('-', '_').replace(' ', '_').replace('.', '_')
            # 创建表
            db.create_table(table_name, columns)
            # 插入数据
            db.insert_data(table_name, columns, data)
        finally:
            db.disconnect()
        
        return JSONResponse(content={
            "message": "File uploaded successfully and imported into database",
            "filename": file.filename,
            "columns": columns,
            "rows": len(data)
        })
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.get("/tables/")
def get_tables():
    """Get all table names"""
    try:
        db = Database()
        try:
            db.connect()
            db.cursor.execute("SHOW TABLES")
            tables = [table[0] for table in db.cursor.fetchall()]
            return JSONResponse(content={"tables": tables})
        finally:
            db.disconnect()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting table names: {str(e)}")

@app.get("/table/{table_name}")
def get_table_data(table_name: str):
    """Get data from specified table"""
    try:
        db = Database()
        try:
            db.connect()
            # 获取表结构
            db.cursor.execute(f"DESCRIBE {table_name}")
            columns = [col[0] for col in db.cursor.fetchall() if col[0] != 'id']
            
            # 获取表数据
            db.cursor.execute(f"SELECT * FROM {table_name}")
            rows = db.cursor.fetchall()
            
            # 转换为字典格式
            data = []
            for row in rows:
                data_dict = {}
                for i, col in enumerate(columns):
                    data_dict[col] = row[i+1]  # 跳过id列
                data.append(data_dict)
            
            return JSONResponse(content={
                "table_name": table_name,
                "columns": columns,
                "data": data,
                "rows": len(data)
            })
        finally:
            db.disconnect()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting table data: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
