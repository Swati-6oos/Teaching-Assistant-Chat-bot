"""
Teaching Assistant Chatbot - Flask Backend
Integrates RAG, Bloom's Taxonomy, Analogies, and Database Management
"""

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import pandas as pd
from sentence_transformers import SentenceTransformer
import chromadb
from transformers import pipeline
import sqlite3
import json
from datetime import datetime
import os

# Import custom modules
from analogies_module import generate_teaching_response, get_analogy, extract_topics_from_text
from bloom_taxonomy import classify_outcome

app = Flask(__name__)
CORS(app)

# Global variables
model = None
collection = None
df = None
db_path = "vtu_syllabus_bloom.db"
llm = None

# Initialize system
def initialize_system():
    """Initialize RAG system, embeddings, and ChromaDB"""
    global model, collection, df
    
    try:
        print("📚 Loading syllabus data...")
        csv_path = "vtu_all_branches_syllabus_cleaned.csv"
        df = pd.read_csv(csv_path)
        df['unit_content'] = df['unit_content'].fillna(df['course_name'])
        df = df[df['unit_content'].notnull() & (df['unit_content'] != '')]
        print(f"✓ Loaded {len(df)} units")
        
        print("🤖 Loading embedding model...")
        model = SentenceTransformer('all-MiniLM-L6-v2')
        print("✓ Model loaded")
        print("🤖 Loading GPT-2 model...")
        global llm
        llm = pipeline("text-generation", model="gpt2")
        print("✓ GPT-2 loaded")
        
        print("💾 Setting up ChromaDB...")
        unit_ids = df.index.astype(str).tolist()
        unit_texts = df['unit_content'].tolist()
        unit_metadata = df.to_dict(orient='records')
        
        embeddings = model.encode(unit_texts, show_progress_bar=False)
        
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
        
        return True
    except Exception as e:
        print(f"❌ Error initializing system: {e}")
        return False

# Database functions
def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def save_conversation(subject, question, response, bloom_level, topics):
    """Save conversation to database"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO conversations (subject, question, response, bloom_level, topics, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (subject, question, response, bloom_level, json.dumps(topics), datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        return True
    except:
        # Table may not exist, create it
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY,
                    subject TEXT,
                    question TEXT,
                    response TEXT,
                    bloom_level INTEGER,
                    topics TEXT,
                    timestamp TEXT
                )
            ''')
            cursor.execute('''
                INSERT INTO conversations (subject, question, response, bloom_level, topics, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (subject, question, response, bloom_level, json.dumps(topics), datetime.now().isoformat()))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error saving conversation: {e}")
            return False

def get_conversation_history(subject):
    """Get conversation history for a subject"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM conversations WHERE subject = ? ORDER BY timestamp DESC LIMIT 20', (subject,))
        history = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return history
    except:
        return []

def get_learning_stats(subject):
    """Get learning statistics for a subject"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get total questions
        cursor.execute('SELECT COUNT(*) as total FROM conversations WHERE subject = ?', (subject,))
        total = cursor.fetchone()['total']
        
        # Get bloom level distribution
        cursor.execute('''
            SELECT bloom_level, COUNT(*) as count FROM conversations 
            WHERE subject = ? GROUP BY bloom_level
        ''', (subject,))
        bloom_dist = {row['bloom_level']: row['count'] for row in cursor.fetchall()}
        
        conn.close()
        
        bloom_names = {1: "Remember", 2: "Understand", 3: "Apply", 
                      4: "Analyze", 5: "Evaluate", 6: "Create"}
        
        return {
            "total_questions": total,
            "bloom_distribution": {bloom_names.get(k, 'Unknown'): v for k, v in bloom_dist.items()}
        }
    except:
        return {"total_questions": 0, "bloom_distribution": {}}

# API Routes

@app.route('/')
def index():
    """Serve main page"""
    return render_template('index.html')

@app.route('/api/subjects', methods=['GET'])
def get_subjects():
    """Get available subjects/branches"""
    try:
        if df is None:
            return jsonify({"error": "System not initialized"}), 500
        
        subjects = df['branch'].unique().tolist() if 'branch' in df.columns else []
        
        # Filter out date-like strings (dates have format like DD-MM-YYYYDD-MM-YYYY)
        valid_subjects = []
        for subject in subjects:
            subject_str = str(subject).strip()
            # Keep only subjects that don't look like dates (contain hyphens between digits)
            if not (subject_str and all(c.isdigit() or c == '-' for c in subject_str)):
                if subject_str and subject_str != 'nan' and subject_str.upper() != 'NAN':
                    valid_subjects.append(subject_str)
        
        return jsonify({"subjects": sorted(list(set(valid_subjects)))})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/courses', methods=['GET'])
def get_courses():
    """Get courses for a subject"""
    try:
        subject = request.args.get('subject')
        if df is None or subject is None:
            return jsonify({"error": "Invalid request"}), 400
        
        courses = df[df['branch'] == subject]['course_name'].unique().tolist() if 'branch' in df.columns else []
        return jsonify({"courses": courses})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """Process user query and return intelligent response"""
    try:
        data = request.json
        question = data.get('question', '').strip()
        subject = data.get('subject', '')
        
        if not question or not subject:
            return jsonify({"error": "Missing question or subject"}), 400
        
        if model is None or collection is None:
            return jsonify({"error": "System not initialized"}), 500
        
        # 1. Extract topics and classify with Bloom's Taxonomy
        topics = extract_topics_from_text(question)
        bloom_level, bloom_confidence = classify_outcome(question)
        
        # 2. Retrieve relevant context using RAG
        query_embedding = model.encode([question])
        results = collection.query(
            query_embeddings=query_embedding,
            n_results=3
        )
        
        context = ""
        source_units = []
        if results['documents'] and results['documents'][0]:
            context = "\n\n".join(results['documents'][0][:2])
            if results['metadatas'] and results['metadatas'][0]:
                source_units = [meta.get('course_name', 'Unknown') for meta in results['metadatas'][0][:2]]
        
        # 3. Use GPT-2 to generate answer from context
        prompt = f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"
        gpt2_output = llm(prompt, max_length=300)
        base_answer = gpt2_output[0]['generated_text'] if gpt2_output else "No answer generated."

        # 4. Generate teaching response with analogies
        teaching_response = generate_teaching_response(question, base_answer)
        
        # 5. Get relevant analogies
        analogies = []
        for topic in set(topics):
            analogy = get_analogy(topic)
            if analogy:
                analogies.append({
                    "topic": topic,
                    "analogy": analogy['analogy'],
                    "explanation": analogy['explanation'],
                    "example": analogy['example']
                })
        
        # 6. Prepare response
        response_data = {
            "answer": teaching_response,
            "bloom_level": bloom_level,
            "bloom_name": ["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"][bloom_level - 1],
            "bloom_confidence": round(bloom_confidence, 2),
            "topics": topics,
            "analogies": analogies,
            "source_units": source_units,
            "context": context
        }
        
        # 7. Save to database
        save_conversation(subject, question, json.dumps(response_data), bloom_level, topics)
        
        return jsonify(response_data)
    
    except Exception as e:
        return jsonify({"error": f"Error processing query: {str(e)}"}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get conversation history"""
    try:
        subject = request.args.get('subject', '')
        if not subject:
            return jsonify({"error": "Subject not provided"}), 400
        
        history = get_conversation_history(subject)
        return jsonify({"history": history})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get learning statistics"""
    try:
        subject = request.args.get('subject', '')
        if not subject:
            return jsonify({"error": "Subject not provided"}), 400
        
        stats = get_learning_stats(subject)
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/analogy', methods=['GET'])
def get_single_analogy():
    """Get analogy for a specific topic"""
    try:
        topic = request.args.get('topic', '').strip()
        if not topic:
            return jsonify({"error": "Topic not provided"}), 400
        
        analogy = get_analogy(topic)
        if analogy:
            return jsonify(analogy)
        else:
            return jsonify({"error": "No analogy found for this topic"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/syllabus', methods=['GET'])
def get_syllabus():
    """Get syllabus content for a course"""
    try:
        subject = request.args.get('subject', '')
        course = request.args.get('course', '')
        
        if not subject or not course or df is None:
            return jsonify({"error": "Invalid request"}), 400
        
        course_data = df[(df['branch'] == subject) & (df['course_name'] == course)]
        
        if course_data.empty:
            return jsonify({"error": "Course not found"}), 404
        
        # Convert to dict, handling NaN values
        course_dict = course_data.to_dict(orient='records')[0]
        for key in course_dict:
            if pd.isna(course_dict[key]):
                course_dict[key] = None
        
        return jsonify(course_dict)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "model_loaded": model is not None,
        "rag_ready": collection is not None,
        "database": "sqlite",
        "timestamp": datetime.now().isoformat()
    })

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Route not found"}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("🚀 INITIALIZING TEACHING ASSISTANT SYSTEM")
    print("=" * 60)
    
    if initialize_system():
        print("\n✅ System initialized successfully!")
        print("🌐 Starting Flask server on http://127.0.0.1:5000")
        app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)
    else:
        print("\n❌ Failed to initialize system")
