# test_conn.py
from sqlalchemy import create_engine, text
import config

def main():
    try:
        engine = create_engine(config.SQLALCHEMY_DATABASE_URI, future=True)
        with engine.connect() as conn:
            res = conn.execute(text("SELECT 1"))
            print("Conexión OK, SELECT 1 =", res.scalar())
    except Exception as e:
        print("Error de conexión:", e)

if __name__ == "__main__":
    main()
