import mysql.connector
from dotenv import load_dotenv
import os

# 加载环境变量
load_dotenv()

def delete_table(table_name):
    """删除指定的表"""
    try:
        # 建立数据库连接
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )
        
        cursor = connection.cursor()
        
        # 检查表格是否存在
        cursor.execute(f"SHOW TABLES LIKE '{table_name}'")
        if cursor.fetchone():
            # 执行删除表操作
            cursor.execute(f"DROP TABLE {table_name}")
            connection.commit()
            print(f"表 {table_name} 删除成功")
        else:
            print(f"表 {table_name} 不存在")
            
    except mysql.connector.Error as err:
        print(f"删除表 {table_name} 时出错: {err}")
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

if __name__ == "__main__":
    # 要删除的表名列表
    tables_to_delete = ["state_population"]
    
    for table in tables_to_delete:
        delete_table(table)
