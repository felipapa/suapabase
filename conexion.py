from psycopg.rows import dict_row
from dotenv import load_dotenv
import psycopg, os

load_dotenv()

PASSWORD_ENV = os.getenv("PASSWORD_SUPABASE")
URL_SUPABASE = f"postgresql://postgres.zhbuxdwhtxtuyvkawsrx:{PASSWORD_ENV}@aws-0-us-east-1.pooler.supabase.com:5432/postgres"

def getconexion():
    conn = psycopg.connect(URL_SUPABASE, row_factory=dict_row)
    try:
        yield conn
    finally:
        conn.commit()
        conn.close()
