import pandas as pd
from sentence_transformers import SentenceTransformer
import chromadb
from transformers import pipeline
from analogies_module import generate_teaching_response, extract_topics_from_text

# Load cleaned syllabus/unit data
csv_path = "vtu_all_branches_syllabus_cleaned.csv"
df = pd.read_csv(csv_path)

# Use only rows with non-empty unit_content, fallback to course_name if needed
df['unit_content'] = df['unit_content'].fillna(df['course_name'])
df = df[df['unit_content'].notnull() & (df['unit_content'] != '')]

if df.empty:
    print("Error: No valid units found. Exiting.")
    exit(1)

# Prepare data for embedding
unit_ids = df.index.astype(str).tolist()
unit_texts = df['unit_content'].tolist()
unit_metadata = df.to_dict(orient='records')

# Load embedding model
model = SentenceTransformer('all-MiniLM-L6-v2')
embeddings = model.encode(unit_texts, show_progress_bar=True)

# Initialize ChromaDB client and collection
client = chromadb.Client()
try:
    collection = client.delete_collection("syllabus_units")
except:
    pass  # Collection may not exist yet

collection = client.create_collection("syllabus_units")

# Add units to ChromaDB with proper embedding format
collection.add(
    ids=unit_ids,
    embeddings=embeddings.tolist(),  # Convert numpy array to list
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

# Combine retrieved unit texts for context
context = "\n\n".join(results['documents'][0])
prompt = f"Context:\n{context}\n\nQuestion: {user_query}\nAnswer:"

# Use HuggingFace GPT-2 for answer generation
llm = pipeline("text-generation", model="gpt2")
output = llm(prompt, max_length=300)

base_answer = output[0]['generated_text']

# Enhance with analogies
enhanced_response = generate_teaching_response(user_query, base_answer)

print("=" * 70)
print("ENHANCED LEARNING RESPONSE WITH ANALOGIES")
print("=" * 70)
print(enhanced_response)
