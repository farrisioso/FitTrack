from pymongo import MongoClient
import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_mysql_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE")
    )

def get_mongo_database():
    client = MongoClient(os.getenv("MONGO_URI"))
    return client[os.getenv("MONGO_DATABASE")]