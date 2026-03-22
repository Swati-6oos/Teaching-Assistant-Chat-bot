"""
Interactive Teaching Assistant
Real-time teaching with analogies, examples, and Bloom's Taxonomy classification
"""

import pandas as pd
from sentence_transformers import SentenceTransformer
import chromadb
from analogies_module import (
    generate_teaching_response,
    get_analogy,
    extract_topics_from_text,
    ANALOGIES_DATABASE
)
from bloom_taxonomy import classify_outcome

def print_header(text):
    """Print formatted header"""
    print(f"\n{'=' * 80}")
    print(f"  {text}")
    print(f"{'=' * 80}\n")

def print_section(title):
    """Print formatted section"""
    print(f"\n{title}")
    print("-" * len(title))

def get_bloom_name(level):
    """Convert Bloom's level to name"""
    names = {1: "Remember", 2: "Understand", 3: "Apply",
             4: "Analyze", 5: "Evaluate", 6: "Create"}
    return names.get(level, "Unknown")

def initialize_system():
    """Initialize the teaching system"""
    print_header("🎓 INITIALIZING TEACHING SYSTEM WITH ANALOGIES")
    
    print("Loading syllabus data...")
    csv_path = "vtu_all_branches_syllabus_cleaned.csv"
    try:
        df = pd.read_csv(csv_path)
        df['unit_content'] = df['unit_content'].fillna(df['course_name'])
        df = df[df['unit_content'].notnull() & (df['unit_content'] != '')]
        print(f"✓ Loaded {len(df)} units")
    except Exception as e:
        print(f"Error loading data: {e}")
        return None, None, None
    
    print("\nLoading embedding model...")
    try:
        model = SentenceTransformer('all-MiniLM-L6-v2')
        print("✓ Model loaded")
    except Exception as e:
        print(f"Error loading model: {e}")
        return None, None, None
    
    print("\nSetting up ChromaDB...")
    try:
        unit_ids = df.index.astype(str).tolist()
        unit_texts = df['unit_content'].tolist()
        unit_metadata = df.to_dict(orient='records')
        
        embeddings = model.encode(unit_texts, show_progress_bar=True)
        
        client = chromadb.Client()
        try:
            client.delete_collection("teaching_units")
        except:
            pass
        
        collection = client.create_collection("teaching_units")
        collection.add(
            ids=unit_ids,
            embeddings=embeddings.tolist(),
            documents=unit_texts,
            metadatas=unit_metadata
        )
        print(f"✓ Indexed {len(unit_ids)} units in ChromaDB")
    except Exception as e:
        print(f"Error setting up ChromaDB: {e}")
        return None, None, None
    
    return model, collection, df

def teach_concept(query, model, collection, df):
    """Teach a concept using analogies and examples"""
    
    print_section(f"❓ Your Question: {query}")
    
    # Extract topics and find analogies
    topics = extract_topics_from_text(query)
    
    # Classify with Bloom's Taxonomy
    bloom_level, confidence = classify_outcome(query)
    
    print(f"📊 Cognitive Level: {get_bloom_name(bloom_level)} "
          f"(Confidence: {confidence:.2f})")
    
    # Retrieve relevant syllabus content
    print("\n🔍 Searching syllabus for relevant content...")
    try:
        query_embedding = model.encode([query])
        results = collection.query(
            query_embeddings=query_embedding,
            n_results=3
        )
        
        if results['documents'] and results['documents'][0]:
            context = "\n".join(results['documents'][0][:2])
            print(f"✓ Found {len(results['documents'][0])} relevant sections")
        else:
            context = f"Information about {query}"
    except:
        context = f"Information about {query}"
    
    # Generate comprehensive explanation
    simple_explanation = f"Key Topic: {query}\n\nContext: {context[:300]}..."
    
    print_section("📖 EXPLANATION WITH ANALOGIES")
    teaching_response = generate_teaching_response(query, simple_explanation)
    print(teaching_response)
    
    # Show direct analogy if available
    analogy = get_analogy(query)
    if analogy:
        print_section("💡 DIRECT ANALOGY")
        print(f"Think of it like: {analogy['analogy']}\n")
        print(f"Why this works: {analogy['explanation']}\n")
        print(f"Real example: {analogy['example']}")
    
    # Show all matching topics with analogies
    if topics:
        print_section("🔗 RELATED CONCEPTS WITH ANALOGIES")
        for topic in set(topics):
            analogy = get_analogy(topic)
            if analogy:
                print(f"\n📌 {topic.upper()}")
                print(f"   Analogy: {analogy['analogy']}")
                print(f"   Example: {analogy['example']}")

def show_all_analogies():
    """Display all available analogies by category"""
    print_header("📚 ALL AVAILABLE ANALOGIES")
    
    categories = {
        "Digital Electronics": ["digital electronics", "binary", "gate", "transistor", "processor", "memory"],
        "Data Structures": ["array", "linked list", "stack", "queue", "tree", "hash table"],
        "Algorithms": ["recursion", "sorting", "binary search", "graph"],
        "Databases": ["database", "index", "join"],
        "Object-Oriented Programming": ["class", "inheritance", "polymorphism", "encapsulation"],
        "Networks": ["tcp", "udp", "ip address", "firewall"],
        "Machine Learning": ["machine learning", "neural network", "training"],
        "Security": ["encryption", "authentication", "hash"]
    }
    
    for category, topics in categories.items():
        print(f"\n{'=' * 60}")
        print(f"  {category}")
        print(f"{'=' * 60}")
        
        for topic in topics:
            analogy = get_analogy(topic)
            if analogy:
                print(f"\n  📌 {topic.upper()}")
                print(f"     Analogy: {analogy['analogy']}")
                print(f"     Explanation: {analogy['explanation']}")
                print(f"     Example: {analogy['example']}")

def main():
    """Main teaching session"""
    print_header("🎓 INTELLIGENT TEACHING ASSISTANT WITH ANALOGIES")
    print("""
Welcome to an AI-powered teaching system that explains concepts using:
  ✓ Real-world analogies for better understanding
  ✓ Concrete examples from everyday life
  ✓ Syllabus content for context
  ✓ Bloom's Taxonomy classification

Type 'help' for commands, 'analogies' to see all, or ask any technical question!
    """)
    
    # Initialize system
    model, collection, df = initialize_system()
    
    if model is None or collection is None:
        print("Failed to initialize system. Exiting.")
        return
    
    print_header("✓ SYSTEM READY")
    
    # Interactive loop
    while True:
        try:
            user_input = input("\n🎓 Ask a question (or 'help'/'quit'): ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == 'quit':
                print("\n👋 Thank you for learning with us!")
                break
            
            elif user_input.lower() == 'help':
                print("""
Commands:
  analogies  - Show all available analogies
  categories - Show all concept categories
  help       - Show this help message
  quit       - Exit the program
  
Examples of questions:
  - What is recursion?
  - Explain binary search
  - How does encryption work?
  - What is a linked list?
                """)
            
            elif user_input.lower() == 'analogies':
                show_all_analogies()
            
            elif user_input.lower() == 'categories':
                print("\nAvailable categories:")
                categories = [
                    "Digital Electronics",
                    "Data Structures",
                    "Algorithms",
                    "Databases",
                    "Object-Oriented Programming",
                    "Networks",
                    "Machine Learning",
                    "Security"
                ]
                for cat in categories:
                    print(f"  • {cat}")
            
            else:
                # Teach the concept
                teach_concept(user_input, model, collection, df)
        
        except KeyboardInterrupt:
            print("\n\n👋 Teaching session ended. Goodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")
            print("Please try again or type 'help' for assistance.")

if __name__ == "__main__":
    main()
