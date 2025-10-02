# Job Market Fit Engine

A comprehensive AI-powered job recommendation system that matches job seekers with relevant positions using advanced NLP and vector search technology.

## 🚀 Features

### Core Functionality
- **Resume Upload & Parsing**: Support for PDF and DOCX files with intelligent text extraction
- **AI-Powered Job Matching**: Uses Sentence-BERT embeddings and FAISS vector search for semantic similarity
- **Real Job Database**: 1.8M+ LinkedIn job postings from 2023-2024
- **Interactive Job Cards**: Detailed job information with like/dislike/apply functionality
- **Modern UI**: Built with React and TailwindCSS for a responsive, professional interface

### Technical Stack
- **Backend**: FastAPI with Python 3.10+
- **ML/NLP**: sentence-transformers, FAISS, scikit-learn
- **Frontend**: React 19 + Vite + TailwindCSS
- **Database**: SQLite (local) with Supabase support planned
- **Document Processing**: PyPDF2, python-docx

## 📁 Project Structure

```
job-market-fit/
├── backend/                    # FastAPI backend
│   ├── main.py                # FastAPI app entrypoint
│   ├── requirements.txt       # Python dependencies
│   ├── models/
│   │   ├── embeddings.py      # Sentence-BERT model handling
│   │   └── recommender.py     # FAISS search & scoring logic
│   ├── services/
│   │   └── resume_parser.py   # PDF/DOCX text extraction
│   ├── data/
│   │   └── archive (5)/       # LinkedIn job dataset
│   │       ├── postings.csv   # Main job postings (1.8M+ records)
│   │       ├── companies/     # Company information
│   │       └── jobs/          # Job details & skills
│   └── utils/
│       └── db.py              # Database utilities
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── App.jsx            # Main React application
│   │   ├── pages/
│   │   │   ├── UploadResume.jsx
│   │   │   └── Recommendations.jsx
│   │   ├── components/
│   │   │   ├── Navbar.jsx
│   │   │   └── JobCard.jsx
│   │   ├── services/
│   │   │   └── api.js         # API service layer
│   │   └── styles/
│   └── package.json
└── README.md
```

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.10+
- Node.js 20+
- npm or yarn

### Backend Setup

1. **Navigate to project directory**:
   ```bash
   cd job-market-fit
   ```

2. **Create and activate virtual environment**:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install Python dependencies**:
   ```bash
   pip install -r backend/requirements.txt
   ```

4. **Start the FastAPI server**:
   ```bash
   cd backend
   python main.py
   ```
   
   The backend will be available at `http://localhost:8000`
   
   **Note**: First startup will take several minutes as it:
   - Downloads the Sentence-BERT model
   - Processes the job dataset
   - Builds the FAISS index
   - Caches processed data for faster subsequent startups

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start development server**:
   ```bash
   npm run dev
   ```
   
   The frontend will be available at `http://localhost:5173`

## 🔧 API Endpoints

### Core Endpoints

- `GET /` - Health check
- `GET /health` - Detailed system status
- `POST /upload-resume` - Upload and parse resume file
- `POST /recommend-jobs` - Get job recommendations
- `GET /jobs/stats` - Job database statistics

### Example Usage

```python
# Upload resume
curl -X POST "http://localhost:8000/upload-resume" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@resume.pdf"

# Get recommendations
curl -X POST "http://localhost:8000/recommend-jobs" \
  -H "Content-Type: application/json" \
  -d '{"resume_text": "Software Engineer with 5 years experience...", "top_k": 10}'
```

## 🧠 How It Works

### 1. Resume Processing
- Upload PDF/DOCX resume files
- Extract text using PyPDF2 and python-docx
- Clean and normalize text for better embedding quality

### 2. AI Analysis
- Generate embeddings using Sentence-BERT model (`all-MiniLM-L6-v2`)
- Create semantic vector representations of resume content
- Support for batch processing and caching

### 3. Job Matching
- Pre-computed embeddings for 50K+ job postings (expandable to full dataset)
- FAISS vector index for fast similarity search
- Cosine similarity scoring with ranking

### 4. Results Display
- Interactive job cards with detailed information
- Similarity scores and ranking
- Company, location, and salary information
- Like/dislike feedback system (planned)

## 📊 Dataset Information

### LinkedIn Job Dataset (2023-2024)
- **Total Records**: 1,853,094 job postings
- **Companies**: 50,000+ unique companies
- **Locations**: Global coverage
- **Fields**: Job titles, descriptions, requirements, salaries, benefits

### Current Processing
- **Active Dataset**: 50,000 jobs (for initial testing)
- **Processing Time**: ~5-10 minutes for full index creation
- **Cache Files**: 
  - `job_embeddings.npy` - Pre-computed embeddings
  - `jobs.index` - FAISS index
  - `processed_jobs.csv` - Cleaned job data

## 🚧 Development Status

### ✅ Completed Features
- [x] Backend API with FastAPI
- [x] Resume parsing (PDF/DOCX)
- [x] Sentence-BERT embedding model
- [x] FAISS vector search
- [x] React frontend with TailwindCSS
- [x] Job recommendation system
- [x] Interactive job cards
- [x] Database integration (SQLite)

### 🔄 In Progress
- [ ] Full dataset processing (1.8M jobs)
- [ ] Psychometric quiz integration
- [ ] User feedback and learning system
- [ ] Advanced filtering options

### 📋 Planned Features
- [ ] Supabase integration for production
- [ ] User authentication
- [ ] Job application tracking
- [ ] Email notifications
- [ ] Advanced analytics dashboard
- [ ] Mobile app (React Native)

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the backend directory:

```env
# Database
DATABASE_URL=sqlite:///./data/job_market.db

# Model Configuration
EMBEDDING_MODEL=all-MiniLM-L6-v2
FAISS_INDEX_TYPE=IndexFlatL2

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
```

### Performance Tuning
- **Batch Size**: Adjust embedding batch size in `recommender.py`
- **Index Type**: Switch between FAISS index types for speed vs. accuracy
- **Cache Strategy**: Enable/disable caching for development vs. production

## 🐛 Troubleshooting

### Common Issues

1. **Backend won't start**:
   - Check Python version (3.10+ required)
   - Verify all dependencies are installed
   - Check if port 8000 is available

2. **Slow first startup**:
   - Normal behavior - downloading models and processing data
   - Subsequent startups will be much faster due to caching

3. **Frontend can't connect to backend**:
   - Ensure backend is running on port 8000
   - Check CORS settings in `main.py`
   - Verify API_BASE_URL in `api.js`

4. **Memory issues with large dataset**:
   - Reduce `nrows` parameter in `recommender.py`
   - Use smaller batch sizes for embedding generation
   - Consider using GPU acceleration for larger datasets

## 📈 Performance Metrics

### Current Performance (50K jobs)
- **Index Creation**: ~5 minutes
- **Query Time**: ~100ms
- **Memory Usage**: ~2GB RAM
- **Accuracy**: High semantic similarity matching

### Scaling Considerations
- **Full Dataset (1.8M jobs)**: Estimated 30-60 minutes processing time
- **Memory Requirements**: 8-16GB RAM recommended
- **Storage**: ~10GB for full dataset with embeddings

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- LinkedIn for providing the job dataset
- Hugging Face for the Sentence-BERT models
- Facebook AI Research for FAISS
- The open-source community for the amazing tools and libraries

---

**Built with ❤️ using React, FastAPI, and AI**

