import hashlib
from infra.database import db
from services.vector_store import VectorStore
# ⚠️ CHECK THIS IMPORT: Ensure this matches your actual file structure
from services.embeddings import embedding_service 

# --- THE FORMATTED BIO ---
BIO_TEXT = """
OFFICIAL BIOGRAPHY: JAMES LEROY PEARSON JR. (Use for Family History & Context)

1. VITAL STATISTICS
   - Full Name: James Leroy Pearson Jr.
   - Alias/Tag: Bartos / UberBartos
   - DOB: September 10, 1983
   - Birthplace: Coffee County, Douglas, Georgia.
   - Education: Grant County High School (Graduated 2001).
   - Current Location: Kentucky (as of 2025).

2. FAMILY LINEAGE
   - Parents: James Leroy Pearson Sr. & Carol Pearson (Born 4/1/1960).
   - Paternal Grandparents: Lowell Pearson (Pearl Harbor Survivor) & Eula Dell Pearson.
   - Maternal Grandparents: Elmer Goode & Alta Goode.
   - Children: 
     1. Jeffery James Pearson (Born 1/18/2008 with Amber Marie Pearson).
     2. James Clayton Pearson (Born 7/31/2009 with Amber Marie Pearson).
   - Partners:
     - Amber Marie Pearson (Ex-Wife, Divorced 2018).
     - Renee Naiper (Partner as of 2025).
     - Alden Maxell Abney (Step-son, Born 9/9/2016).

3. PERSONAL TRAITS & HOBBIES
   - Food: Mastered chopsticks for Chinese food. Favorite burgers: Big Mac, Whopper (Cheese, No Onion), Wendy's Dave's Double.
   - Sweets: Loves chocolate; Hershey bars are the favorite.
   - Music: Plays Guitar and Piano.
   - Childhood: Built treehouses, played in the woods, lifelong four-wheeler rider.
   - Project: Created JASPER to record family history, stories, and events.

4. MEDICAL HISTORY
   - 2006: Back injury from four-wheeler accident.
   - 2022: Hospitalized for 6 days (Fall Risk).
   - 2025: Back condition worsening (L4-L5 issues).
"""

def inject_bio():
    print("🚀 Starting Bio Injection...")
    
    # 1. Setup Data
    filename = "James_Pearson_Bio_Master.txt"
    category = "Biography"
    file_hash = hashlib.md5(BIO_TEXT.encode()).hexdigest()
    
    # 2. Store Document Metadata
    vs = VectorStore()
    print("   - Creating Document Entry...")
    # Note: 'text' is used for file_type here
    doc_id = vs.store_document(filename, "text", category, file_hash) 
    
    # 3. Generate Embedding
    print("   - Generating AI Embeddings...")
    try:
        # ⚠️ CRITICAL: Replace 'get_embedding' with the ACTUAL name from your services/embeddings.py file
        # Common names: get_embedding(text), create_embedding(text), embed_query(text)
        vector = embedding_service.generate_embeddings_batch([BIO_TEXT])[0] 
    except AttributeError:
        print("\n❌ ERROR: Could not find function 'get_embedding' in embedding_service.")
        print("   Run 'grep \"def \" services/embeddings.py' to check the name.")
        return

    # 4. Store the Chunk
    print("   - Saving Content to Database...")
    # store_chunks expects lists, so we wrap our single item in a list
    vs.store_chunks(doc_id, [BIO_TEXT], [vector])
    
    print("\n✅ Success! Bio has been injected into JASPER.")

if __name__ == "__main__":
    inject_bio()
