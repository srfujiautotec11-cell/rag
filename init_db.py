from infra.database import db

def init_database():
    print("Initializing Database Schema...")
    conn = db.connect()
    try:
        with conn.cursor() as cur:
            print("   - Enabling pgvector extension...")
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
            
            print("   - Dropping old tables if they exist...")
            cur.execute("DROP TABLE IF EXISTS chunks;")
            cur.execute("DROP TABLE IF EXISTS documents;")
            
            print("   - Creating 'documents' table...")
            cur.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id SERIAL PRIMARY KEY,
                    filename TEXT NOT NULL,
                    file_type TEXT,
                    category TEXT,
                    file_hash TEXT,
                    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            
            print("   - Creating 'chunks' table...")
            cur.execute("""
                CREATE TABLE IF NOT EXISTS chunks (
                    id SERIAL PRIMARY KEY,
                    document_id INTEGER REFERENCES documents(id) ON DELETE CASCADE,
                    chunk_text TEXT,
                    embedding vector(1024)
                );
            """)
            
            conn.commit()
            print("\nSuccess! Database is ready for JASPER.")
            
    except Exception as e:
        print(f"\nError: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    init_database()