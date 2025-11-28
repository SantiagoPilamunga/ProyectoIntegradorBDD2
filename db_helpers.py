# db_helpers.py (fragmento)
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import config

engine = create_engine(config.SQLALCHEMY_DATABASE_URI, fast_executemany=True)
Session = sessionmaker(bind=engine)

def get_next_val(seq_name: str):
    """
    Devuelve el siguiente valor de la secuencia SQL Server.
    seq_name: por ejemplo 'dbo.seq_Usuario'
    """
    conn = engine.raw_connection()
    try:
        cur = conn.cursor()
        cur.execute(f"SELECT NEXT VALUE FOR {seq_name}")
        row = cur.fetchone()
        conn.commit()
        return int(row[0])
    finally:
        cur.close()
        conn.close()
