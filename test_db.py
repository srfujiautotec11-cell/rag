import psycopg
import sys
try:
    conn = psycopg.connect("postgresql://bartos:jlp91083@192.168.1.169:5432/rag")
    print("Connected to rag!")
    conn.close()
    sys.exit(0)
except Exception as e:
    print("Failed rag:", e)

try:
    conn = psycopg.connect("postgresql://bartos:jlp91083@192.168.1.169:5432/rag_db")
    print("Connected to rag_db!")
    conn.close()
    sys.exit(0)
except Exception as e:
    print("Failed rag_db:", e)
