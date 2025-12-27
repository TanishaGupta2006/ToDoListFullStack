import os
import cx_Oracle

os.add_dll_directory(r"C:\oracle\instantclient_23_0")

USERNAME = "system"
PASSWORD = "tanisha"
DSN = "localhost:1521/XE"

def get_connection():
    return cx_Oracle.connect(
        user=USERNAME,
        password=PASSWORD,
        dsn=DSN
    )
