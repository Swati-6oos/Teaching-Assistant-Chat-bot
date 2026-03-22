"""
Teaching Assistant with Analogies
Comprehensive system that explains topics using RAG, Bloom's Taxonomy, and real-world analogies.
"""

import pandas as pd
from sentence_transformers import SentenceTransformer
import chromadb
from analogies_module import generate_teaching_response, get_analogy, extract_topics_from_text
from bloom_taxonomy import classify_outcome

# Load cleaned syllabus/unit data
print("📚 Loading syllabus data...")
csv_path = "vtu_all_branches_syllabus_cleaned.csv"
df = pd.read_csv(csv_path)

# Use only rows with non-empty unit_content, fallback to course_name if needed
df['unit_content'] = df['unit_content'].fillna(df['course_name'])
df = df[df['unit_content'].notnull() & (df['unit_content'] != '')]

if df.empty:
    print("Error: No valid units found. Exiting.")
    exit(1)

print(f"✓ Loaded {len(df)} units from syllabus")

# Prepare data for embedding
unit_ids = df.index.astype(str).tolist()
unit_texts = df['unit_content'].tolist()
unit_metadata = df.to_dict(orient='records')

# Load embedding model
print("\n🤖 Loading embedding model (this may take a moment)...")
model = SentenceTransformer('all-MiniLM-L6-v2')
embeddings = model.encode(unit_texts, show_progress_bar=True)

print("✓ Embeddings created successfully")

# Initialize ChromaDB client and collection
print("\n💾 Setting up ChromaDB for semantic search...")
client = chromadb.Client()
try:
    client.delete_collection("teaching_units")
except:
    pass

collection = client.create_collection("teaching_units")

# Add units to ChromaDB with proper embedding format
collection.add(
    ids=unit_ids,
    embeddings=embeddings.tolist(),
    documents=unit_texts,
    metadatas=unit_metadata
)

print(f"✓ Indexed {len(unit_ids)} units in ChromaDB")

# Interactive teaching session
print("\n" + "=" * 80)
print("🎓 INTELLIGENT TEACHING ASSISTANT WITH ANALOGIES")
print("=" * 80)
print("\nI can explain technical concepts with real-world analogies and examples!")
print("Ask me anything about: Digital Electronics, Data Structures, Algorithms,")
print("Databases, OOP, Networks, Machine Learning, and Security Concepts.\n")

example_queries = [
    "Explain binary search",
    "What is a linked list?",
    "How do gates work in digital electronics?",
    "Explain recursion",
    "What is object-oriented programming?"
]

print("📌 Example questions you can ask:")
for i, query in enumerate(example_queries, 1):
    print(f"   {i}. {query}")

print("\n" + "-" * 80)

# Define a set of curated teaching queries
teaching_queries = [
    ("Explain binary representation", "Digital Electronics"),
    ("What is a data structure?", "Data Structures"),
    ("How does recursion work?", "Algorithms"),
    ("Explain database indexing", "Databases"),
    ("What is inheritance in OOP?", "Object-Oriented Programming"),
]

for query, category in teaching_queries:
    print(f"\n\n{'=' * 80}")
    print(f"📚 Category: {category}")
    print(f"{'=' * 80}\n")
    print(f"❓ Question: {query}\n")
    
    # Retrieve relevant context using semantic search
    print("🔍 Searching for relevant content in syllabus...")
    query_embedding = model.encode([query])
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=3
    )
    
    # Combine retrieved unit texts for context
    if results['documents'] and results['documents'][0]:
        context = "\n\n".join(results['documents'][0][:2])  # Use top 2 results
    else:
        context = f"Context about {query}"
    
    # Create a simple explanation based on the context
    simple_explanation = f"Based on the syllabus content: {context[:200]}...\n\n"
    simple_explanation += f"Key concept: {query}"
    
    # Extract Bloom's taxonomy level for this query
    bloom_level, confidence = classify_outcome(query)
    bloom_names = {
        1: "Remember", 2: "Understand", 3: "Apply",
        4: "Analyze", 5: "Evaluate", 6: "Create"
    }
    
    print(f"📊 Bloom's Level: {bloom_names[bloom_level]} (Confidence: {confidence:.2f})")
    
    # Extract topics for analogies
    topics = extract_topics_from_text(query)
    print(f"🔎 Related concepts found: {', '.join(topics) if topics else 'Various topics'}")
    
    # Generate comprehensive teaching response with analogies
    teaching_response = generate_teaching_response(query, simple_explanation)
    print(teaching_response)
    
    print("\n" + "-" * 80)

print("\n\n" + "=" * 80)
print("✨ TEACHING SESSION COMPLETE")
print("=" * 80)
print("""
📖 What you've learned:
   ✓ Technical concepts explained with real-world analogies
   ✓ Connections to familiar everyday objects and situations
   ✓ Concrete examples to reinforce understanding
   ✓ Cognitive levels of your learning objectives (Bloom's Taxonomy)

🎯 Next steps:
   - Run interactive_teaching_assistant.py for interactive mode
   - Use rag_chromadb_gpt2.py for AI-powered explanations
   - Check analyze_bloom_taxonomy.py for curriculum assessment

💡 Remember: Analogies are powerful learning tools that connect new concepts
   to existing knowledge, making complex ideas easier to understand!
""")
