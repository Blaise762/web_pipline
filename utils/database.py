import mysql.connector
from dotenv import load_dotenv
import os

# 加载环境变量
load_dotenv()

class Database:
    def __init__(self):
        self.host = os.getenv("DB_HOST")
        self.port = os.getenv("DB_PORT")
        self.user = os.getenv("DB_USER")
        self.password = os.getenv("DB_PASSWORD")
        self.database = os.getenv("DB_NAME")
        self.connection = None
        self.cursor = None
    
    def connect(self):
        """建立数据库连接"""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database
            )
            self.cursor = self.connection.cursor()
            print("数据库连接成功")
        except mysql.connector.Error as err:
            print(f"数据库连接错误: {err}")
            raise
    
    def disconnect(self):
        """关闭数据库连接"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        print("数据库连接已关闭")
    
    def create_table(self, table_name, columns):
        """创建表"""
        try:
            # 检查表是否存在
            self.cursor.execute(f"SHOW TABLES LIKE '{table_name}'")
            if not self.cursor.fetchone():
                # 构建创建表的SQL语句，处理列名中的特殊字符
                sanitized_columns = [col.replace('/', '_').replace('-', '_').replace(' ', '_').replace('.', '_').replace(':', '_') for col in columns]
                column_definitions = ", ".join([f"{col} VARCHAR(255)" for col in sanitized_columns])
                create_table_sql = f"CREATE TABLE {table_name} (id INT AUTO_INCREMENT PRIMARY KEY, {column_definitions})"
                self.cursor.execute(create_table_sql)
                self.connection.commit()
                print(f"表 {table_name} 创建成功")
            else:
                print(f"表 {table_name} 已存在")
        except mysql.connector.Error as err:
            print(f"创建表错误: {err}")
            raise
    
    def insert_data(self, table_name, columns, data):
        """插入数据"""
        try:
            # 构建插入数据的SQL语句，处理列名中的特殊字符
            sanitized_columns = [col.replace('/', '_').replace('-', '_').replace(' ', '_').replace('.', '_').replace(':', '_') for col in columns]
            placeholders = ", ".join(["%s" for _ in sanitized_columns])
            column_names = ", ".join(sanitized_columns)
            insert_sql = f"INSERT INTO {table_name} ({column_names}) VALUES ({placeholders})"
            
            # 执行批量插入
            self.cursor.executemany(insert_sql, data)
            self.connection.commit()
            print(f"成功插入 {self.cursor.rowcount} 条记录")
        except mysql.connector.Error as err:
            print(f"插入数据错误: {err}")
            raise
    
    def get_all_data(self, table_name):
        """获取表中所有数据"""
        try:
            self.cursor.execute(f"SELECT * FROM {table_name}")
            return self.cursor.fetchall()
        except mysql.connector.Error as err:
            print(f"查询数据错误: {err}")
            raise
