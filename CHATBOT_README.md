# 🎓 Teaching Assistant Chatbot - Web UI

Complete interactive web-based teaching assistant that integrates:
- ✅ **RAG System** (Retrieval-Augmented Generation) for syllabus search
- ✅ **Bloom's Taxonomy** for cognitive level classification
- ✅ **Teaching with Analogies** for real-world explanations
- ✅ **SQLite Database** for conversation tracking and analytics
- ✅ **Real-time Chat Interface** with modern UI
- ✅ **Learning Statistics** and progress tracking

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements_web.txt
```

### 2. Run the Application
```bash
python app.py
```

The application will start on `http://127.0.0.1:5000`

### 3. Open in Browser
Navigate to `http://127.0.0.1:5000` in your web browser.

## 📋 Features

### 🎯 Subject & Course Selection
- Select from available VTU branches (subjects)
- Choose specific courses within each subject
- Subject-specific learning tracking

### 💬 Interactive Chat
- Ask questions in natural language
- Real-time AI responses with citations
- Automatic analogy generation
- Bloom's Taxonomy classification

### 📊 Real-time Analytics
- **Learning Statistics Panel** shows:
  - Total questions asked per subject
  - Bloom's level distribution (Remember → Create)
  - Question history
  - Performance insights

### 💡 Analogies & Explanations
- 50+ curated analogies for technical concepts
- Real-world examples and comparisons
- Automatic topic extraction
- Contextual analogy matching

### 📚 Content Integration
- Semantic search through entire syllabus
- Source unit citations
- Bloom's taxonomy level for each query
- Relevance scoring

### 📖 Conversation History
- Automatically saved conversations
- Queryable history by subject
- Analytics on learning patterns

## 🏗️ Architecture

### Backend (Flask)
- **app.py** - Main Flask server with API routes
- **API Endpoints:**
  - `GET /` - Serve main UI
  - `GET /api/subjects` - List available subjects
  - `GET /api/courses?subject=X` - Get courses for subject
  - `POST /api/chat` - Process user query
  - `GET /api/history?subject=X` - Get conversation history
  - `GET /api/stats?subject=X` - Get learning statistics
  - `GET /api/analogy?topic=X` - Get specific analogy
  - `GET /api/syllabus?subject=X&course=Y` - Get syllabus content
  - `GET /api/health` - System health check

### Frontend (HTML/CSS/JavaScript)
- **templates/index.html** - Complete web UI
  - **Left Sidebar:** Subject selection, course selection, learning stats
  - **Main Chat Area:** Conversation display and message input
  - **Right Panel:** Topics, analogies, Bloom's info, source units

### Integration Points
```
User Query
    ↓
[Flask Backend]
    ├─ Topic Extraction (analogies_module.py)
    ├─ Bloom's Classification (bloom_taxonomy.py)
    ├─ RAG Retrieval (chromadb)
    ├─ Analogy Matching
    └─ Database Storage
    ↓
[Enhanced Response]
    ├─ Main Explanation
    ├─ Real-world Analogies
    ├─ Bloom's Metadata
    └─ Source Citations
    ↓
[Frontend Display]
    ├─ Formatted Message
    ├─ Analogy Boxes
    ├─ Metadata Badges
    └─ Right Panel Updates
```

## 📱 UI Layout

```
┌─────────────────────────────────────────────────────────────┐
│                  Teaching Assistant Chatbot                 │
├──────────┬──────────────────────────────┬───────────────────┤
│ Sidebar  │                              │   Right Panel     │
│          │   Chat Area                  │   - Topics        │
│ Subject  │                              │   - Analogies     │
│ Course   │   [Messages Display]         │   - Bloom's Info  │
│ Stats    │                              │   - Sources       │
│ History  │   ┌──────────────────────┐   │                   │
│          │   │ Input Area & Send    │   │                   │
└──────────┴───┴──────────────────────┴───┴───────────────────┘
```

## 🎨 Visual Features

### Color Scheme
- **Purple Gradient:** Primary theme (#667eea → #764ba2)
- **Pink Gradient:** Bot responses (#f093fb → #f5576c)
- **Bloom's Levels:** Color-coded by cognitive level
  - Remember: Red (#ff6b6b)
  - Understand: Yellow (#ffd43b)
  - Apply: Green (#94d82d)
  - Analyze: Cyan (#37b7c3)
  - Evaluate: Blue (#748ffc)
  - Create: Orange (#ff922b)

### Responsive Design
- ✅ Desktop (1600px+)
- ✅ Tablet (768px-1024px)
- ✅ Mobile (< 768px)

## 📊 Database Schema

### Conversations Table
```sql
CREATE TABLE conversations (
    id INTEGER PRIMARY KEY,
    subject TEXT,
    question TEXT,
    response TEXT,
    bloom_level INTEGER,
    topics TEXT,
    timestamp TEXT
)
```

## 🔧 Configuration

### Environment Variables (Optional)
```bash
FLASK_DEBUG=False
FLASK_ENV=production
FLASK_PORT=5000
```

### Database
- Default: `vtu_syllabus_bloom.db` (SQLite)
- Location: Project root directory
- Auto-creation on first run

## 🧠 System Components

### 1. **Analogies Module** (`analogies_module.py`)
- 50+ curated analogies
- Topic-based retrieval
- Context-aware matching

### 2. **Bloom's Taxonomy** (`bloom_taxonomy.py`)
- 6-level classification (Remember → Create)
- Confidence scoring
- Cognitive level assessment

### 3. **RAG System** (ChromaDB)
- Semantic search through syllabus
- Vector embeddings (SentenceTransformer)
- Context retrieval

### 4. **Data Layer** (SQLite)
- Conversation storage
- Analytics tracking
- History management

## 📈 Analytics Available

### Learning Statistics
- Total questions per subject
- Bloom's level distribution
- Question frequency
- Topic analysis

### Performance Metrics
- Average Bloom's level
- Topic coverage
- Learning progression
- Time tracking

## 🎓 Educational Benefits

1. **Adaptive Learning**: Responses adapt to Bloom's level
2. **Conceptual Clarity**: Real-world analogies improve understanding
3. **Progress Tracking**: Analytics show learning journey
4. **Self-Paced**: Learn at your own pace with immediate feedback
5. **Comprehensive**: Access entire syllabus through natural language

## 🐛 Troubleshooting

### Issue: "System not initialized"
**Solution**: Ensure all dependencies are installed and embedding models are downloaded
```bash
pip install -r requirements_web.txt
```

### Issue: Port 5000 already in use
**Solution**: Change port in app.py or kill existing process
```bash
# Change port in app.py:
app.run(port=5001)  # Use different port
```

### Issue: Slow response times
**Solution**: First request downloads embedding model. Subsequent requests are faster.
- First chat: ~30-60 seconds (model download)
- After that: ~2-5 seconds per response

### Issue: Database locked error
**Solution**: Restart Flask server
```bash
# Kill Flask and restart
python app.py
```

## 📚 Example Queries

Try these questions:
- "Explain binary search with an example"
- "What is recursion?"
- "How do databases work?"
- "Explain object-oriented programming"
- "What is machine learning?"
- "How do trees work in data structures?"

## 🔮 Future Enhancements

Potential additions:
1. **Multi-language Support** - Hindi, regional languages
2. **Voice Input/Output** - Audio-based interaction
3. **Export Conversations** - Save learning sessions as PDF
4. **Adaptive Difficulty** - Adjust complexity based on performance
5. **Peer Collaboration** - Share learning sessions
6. **Custom Analogies** - User-created analogies
7. **Mobile App** - Native mobile application
8. **Video Integration** - Embedded explanatory videos
9. **Assessment Mode** - Quiz generation from conversations
10. **Integration with LMS** - Canvas, Moodle, Blackboard

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review logs in Flask console
3. Ensure all files are present:
   - `app.py`
   - `templates/index.html`
   - `analogies_module.py`
   - `bloom_taxonomy.py`
   - Cleaned syllabus CSV files

## 📄 Files Structure

```
mini_project_code/
├── app.py                           # Flask backend
├── templates/
│   └── index.html                   # Web UI
├── analogies_module.py              # Analogies system
├── bloom_taxonomy.py                # Bloom's Taxonomy
├── vtu_all_branches_syllabus_cleaned.csv
├── vtu_syllabus_bloom.db            # SQLite database (auto-created)
└── requirements_web.txt             # Dependencies
```

## 🎉 Getting Started Checklist

- [ ] Install dependencies: `pip install -r requirements_web.txt`
- [ ] Ensure CSV files exist: `vtu_all_branches_syllabus_cleaned.csv`
- [ ] Run Flask app: `python app.py`
- [ ] Open browser: `http://127.0.0.1:5000`
- [ ] Select a subject from dropdown
- [ ] Ask your first question!
- [ ] Watch learning statistics update
- [ ] Explore analogies in right panel

---

**Happy Learning! 🚀**

Transform your learning experience with AI-powered education that explains concepts through real-world analogies and cognitive science principles. 🎓
