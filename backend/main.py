from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from pydantic import BaseModel
import sys
import os

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

app = FastAPI(
    title="Job Market Fit Engine",
    description="AI-powered job recommendation system",
    version="1.0.0"
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],  # Specific origins for development
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
)

class ResumeTextRequest(BaseModel):
    resume_text: str
    top_k: int = 10

@app.get("/ping")
async def ping():
    """Basic health check endpoint"""
    return {"message": "pong", "status": "ok"}

@app.get("/health")
async def health():
    """Detailed health check endpoint"""
    try:
        # Import here to avoid startup issues
        from models.recommender import load_job_data
        jobs_df, embeddings, index = load_job_data()
        
        return {
            "status": "healthy",
            "message": "All systems operational",
            "data": {
                "total_jobs": int(len(jobs_df)),
                "embeddings_shape": list(embeddings.shape),
                "index_size": int(index.ntotal)
            }
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"System error: {str(e)}",
            "data": None
        }

@app.get("/jobs/stats")
async def get_job_stats():
    """Get job database statistics"""
    try:
        # Import here to avoid startup issues
        from models.recommender import load_job_data
        jobs_df, embeddings, index = load_job_data()
        
        # Calculate some basic stats
        stats = {
            "total_jobs": int(len(jobs_df)),
            "companies": int(jobs_df['name'].nunique()) if 'name' in jobs_df.columns else 0,
            "locations": int(jobs_df['location'].nunique()) if 'location' in jobs_df.columns else 0,
            "avg_salary": float(jobs_df['med_salary'].mean()) if 'med_salary' in jobs_df.columns else 0.0,
            "embeddings_dimension": int(embeddings.shape[1]) if len(embeddings.shape) > 1 else 0
        }
        
        return {
            "success": True,
            "stats": stats
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "stats": None
        }

@app.options("/{path:path}")
async def options_handler(path: str):
    """Handle preflight OPTIONS requests for CORS"""
    return {"message": "OK"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Job Market Fit Engine API"}

@app.post("/recommend-jobs")
async def recommend_jobs(request: ResumeTextRequest):
    """Send resume text to get job recommendations"""
    try:
        if not request.resume_text.strip():
            raise HTTPException(status_code=400, detail="Resume text cannot be empty")
        
        # Import here to avoid startup issues
        from models.recommender import find_similar_jobs
        recommendations = find_similar_jobs(request.resume_text, top_k=request.top_k)
        
        return {
            "success": True,
            "message": "Recommendations generated successfully",
            "resume_text": request.resume_text[:200] + "..." if len(request.resume_text) > 200 else request.resume_text,
            "recommendations": recommendations,
            "total_found": len(recommendations)
        }
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"API Error (text): {str(e)}")
        print(f"Traceback: {error_details}")
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")

@app.post("/upload-resume")
async def upload_resume(file: UploadFile = File(...)):
    """Upload resume file to get job recommendations"""
    try:
        print(f"Received file upload: {file.filename}")
        
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
            
        file_extension = file.filename.split('.')[-1].lower()
        if file_extension not in ['pdf', 'docx', 'doc']:
            raise HTTPException(status_code=400, detail="Unsupported file type")
        
        file_content = await file.read()
        print(f"File size: {len(file_content)} bytes")
        
        # Import here to avoid startup issues
        from services.resume_parser import extract_text
        resume_text = extract_text(file_content, file_extension)
        
        if not resume_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from resume")
        
        print(f"Extracted text length: {len(resume_text)} characters")
        
        # Import here to avoid startup issues
        from models.recommender import find_similar_jobs
        recommendations = find_similar_jobs(resume_text, top_k=10)
        
        print(f"Generated {len(recommendations)} recommendations")
        
        return {
            "success": True,
            "message": "Recommendations generated successfully",
            "resume_text": resume_text[:200] + "..." if len(resume_text) > 200 else resume_text,
            "recommendations": recommendations,
            "total_found": len(recommendations)
        }
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"API Error (file upload): {str(e)}")
        print(f"Traceback: {error_details}")
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
