import pandas as pd
from sentence_transformers import SentenceTransformer
import chromadb

# Load cleaned syllabus/unit data
csv_path = "vtu_all_branches_syllabus_cleaned.csv"
df = pd.read_csv(csv_path)

# Use only rows with non-empty unit_content; fill NaNs with placeholder
df = df.fillna('').copy()
df = df[df['unit_content'].astype(str).str.strip() != '']

if len(df) == 0:
    print("Warning: No valid unit_content found. Using all rows with course_name as fallback.")
    df = pd.read_csv(csv_path).fillna('')
    df = df[df['course_name'].astype(str).str.strip() != '']
    df['unit_content'] = df['course_name']

# Prepare data for embedding
unit_ids = df.index.astype(str).tolist()
unit_texts = df['unit_content'].astype(str).tolist()
unit_metadata = df.to_dict(orient='records')

# Load embedding model
model = SentenceTransformer('all-MiniLM-L6-v2')
embeddings = model.encode(unit_texts, show_progress_bar=True)

# Initialize ChromaDB client and collection
import chromadb
client = chromadb.Client()
collection = client.create_collection("syllabus_units")

# Add units to ChromaDB
collection.add(
    ids=unit_ids,
    embeddings=embeddings,
    documents=unit_texts,
    metadatas=unit_metadata
)

print(f"Inserted {len(unit_ids)} units into ChromaDB.")

# Example: Query for similar units to a user question
user_query = "Explain the basics of digital electronics."
query_embedding = model.encode([user_query])
results = collection.query(
    query_embeddings=query_embedding,
    n_results=5
)

print("Top 5 relevant units:")
for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
    print(f"Branch: {meta['branch']}, Course: {meta['course_name']}, Unit: {meta['unit_number']}")
    print(doc)
    print("---")
