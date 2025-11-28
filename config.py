# config.py
# Lee credenciales desde .env si existe; si no, usa valores por defecto
from dotenv import load_dotenv
import os
from urllib.parse import quote_plus

load_dotenv()

# Valores por defecto basados en tu JSON
DB_SERVER = os.getenv('DB_SERVER', 'DESKTOP-BBHOA2A')
DB_NAME = os.getenv('DB_NAME', 'ProyectoIntegrador')
DB_USER = os.getenv('DB_USER', 'projectadmin_login')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'Password_Admin_123')
ODBC_DRIVER = os.getenv('ODBC_DRIVER', 'ODBC Driver 17 for SQL Server')
TRUSTED_CONNECTION = os.getenv('TRUSTED_CONNECTION', 'False').lower() in ('1','true','yes')

# Construir cadena ODBC de forma segura
if TRUSTED_CONNECTION:
    odbc_str = (
        f"DRIVER={{{ODBC_DRIVER}}};"
        f"SERVER={DB_SERVER};"
        f"DATABASE={DB_NAME};"
        "Trusted_Connection=yes;"
    )
else:
    odbc_str = (
        f"DRIVER={{{ODBC_DRIVER}}};"
        f"SERVER={DB_SERVER};"
        f"DATABASE={DB_NAME};"
        f"UID={DB_USER};"
        f"PWD={DB_PASSWORD};"
    )

# SQLAlchemy espera la URL. Usamos odbc_connect para evitar problemas con caracteres.
SQLALCHEMY_DATABASE_URI = f"mssql+pyodbc:///?odbc_connect={quote_plus(odbc_str)}"

# También exporto valores individuales por si los usas en scripts pyodbc
DB_ODBC_STR = odbc_str
DB_DRIVER = ODBC_DRIVER
DB_SERVER_RAW = DB_SERVER
DB_NAME_RAW = DB_NAME
DB_USER_RAW = DB_USER
DB_PASSWORD_RAW = DB_PASSWORD

SECRET_KEY = os.getenv('SECRET_KEY', 'cambiar_esto_por_una_clave_segura')
