from typing import List, Dict, Optional, Tuple
from infra.database import db
from services.embeddings import embedding_service
import json

class VectorStore:
    def store_document(self, filename: str, file_type: str, category: str, file_hash: str) -> int:
        conn = None
        try:
            conn = db.connect()
            with conn.cursor() as cur:
                # Ensure pgvector extension is enabled (safe to run even if already exists)
                cur.execute("CREATE EXTENSION IF NOT EXISTS vector")

                cur.execute(
                    """
                    SELECT id FROM documents WHERE file_hash = %s
                    """,
                    (file_hash,)
                )
                existing = cur.fetchone()
                
                if existing:
                    document_id = existing[0]
                    # Update upload_date so the document moves to the top of the list
                    cur.execute("UPDATE documents SET upload_date = CURRENT_TIMESTAMP WHERE id = %s", (document_id,))
                    # If document exists, delete old chunks to ensure a clean re-import.
                    cur.execute("DELETE FROM chunks WHERE document_id = %s", (document_id,))
                    conn.commit()
                    return document_id
                
                cur.execute(
                    """
                    INSERT INTO documents (filename, file_type, category, file_hash)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id
                    """,
                    (filename, file_type, category, file_hash)
                )
                result = cur.fetchone()
                conn.commit()
                if result:
                    return result[0]
                raise Exception("Failed to insert document")
        except Exception as e:
            if conn and not conn.closed:
                conn.rollback()
            raise Exception(f"Database error while storing document: {str(e)}")
        finally:
            if conn:
                conn.close()
    
    def store_chunks(self, document_id: int, chunks: List[str], embeddings: List[List[float]]):
        conn = None
        try:
            conn = db.connect()
            with conn.cursor() as cur:
                # Prepare data for batch insertion
                data = [(document_id, chunk, embedding) for chunk, embedding in zip(chunks, embeddings)]
                
                cur.executemany(
                    "INSERT INTO chunks (document_id, chunk_text, embedding) VALUES (%s, %s, %s)",
                    data
                )
                conn.commit()
        except Exception as e:
            if conn and not conn.closed:
                conn.rollback()
            raise Exception(f"Database error while storing chunks: {str(e)}")
        finally:
            if conn:
                conn.close()
    
    def search_similar(self, query_embedding: List[float], top_k: int = 5) -> List[Dict]:
        conn = None
        try:
            conn = db.connect()
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT 
                        c.id,
                        c.chunk_text,
                        d.filename,
                        d.category,
                        1 - (c.embedding <=> %s::vector) as similarity
                    FROM chunks c
                    JOIN documents d ON c.document_id = d.id
                    ORDER BY c.embedding <=> %s::vector
                    LIMIT %s
                    """,
                    (query_embedding, query_embedding, top_k)
                )
                results = []
                for row in cur.fetchall():
                    results.append({
                        "chunk_id": row[0],
                        "text": row[1],
                        "filename": row[2],
                        "category": row[3],
                        "similarity": float(row[4])
                    })
                return results
        except Exception as e:
            raise Exception(f"Database error during similarity search: {str(e)}")
        finally:
            if conn:
                conn.close()
    
    def get_all_documents(self) -> List[Dict]:
        conn = None
        try:
            conn = db.connect()
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT 
                        d.id, 
                        d.filename, 
                        d.file_type, 
                        d.category, 
                        d.upload_date, 
                        COUNT(c.id) as total_chunks
                    FROM documents d
                    LEFT JOIN chunks c ON d.id = c.document_id
                    GROUP BY d.id
                    ORDER BY d.upload_date DESC
                    """
                )
                results = []
                for row in cur.fetchall():
                    results.append({
                        "id": row[0],
                        "filename": row[1],
                        "file_type": row[2],
                        "category": row[3],
                        "upload_date": row[4],
                        "total_chunks": row[5]
                    })
                return results
        finally:
            if conn:
                conn.close()
    
    def delete_document(self, document_id: int):
        conn = None
        try:
            conn = db.connect()
            with conn.cursor() as cur:
                cur.execute("DELETE FROM chunks WHERE document_id = %s", (document_id,))
                cur.execute("DELETE FROM documents WHERE id = %s", (document_id,))
                conn.commit()
        except Exception as e:
            if conn and not conn.closed:
                conn.rollback()
            raise Exception(f"Database error while deleting document: {str(e)}")
        finally:
            if conn:
                conn.close()

    def wipe_all_data(self):
        """Deletes ALL documents and chunks from the database."""
        conn = None
        try:
            conn = db.connect()
            with conn.cursor() as cur:
                # Delete from documents table. 
                # Assuming ON DELETE CASCADE is set for chunks, this will clear both.
                # If not, we delete chunks first to be safe.
                cur.execute("DELETE FROM chunks")
                cur.execute("DELETE FROM documents")
                conn.commit()
        except Exception as e:
            if conn and not conn.closed:
                conn.rollback()
            raise Exception(f"Database error while wiping all data: {str(e)}")
        finally:
            if conn:
                conn.close()

vector_store = VectorStore()
