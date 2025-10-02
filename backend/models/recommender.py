import pandas as pd
import numpy as np
import faiss
import os
import sys

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.embeddings import get_embedding

def precompute_job_embeddings():
    """Precompute embeddings for all jobs and save to files"""
    
    # File paths (relative to backend directory)
    postings_file = "data/archive (5)/postings.csv"
    companies_file = "data/archive (5)/companies/companies.csv"
    salaries_file = "data/archive (5)/jobs/salaries.csv"
    
    # Output files
    embeddings_file = "data/job_embeddings.npy"
    index_file = "data/jobs.index"
    processed_jobs_file = "data/processed_jobs.csv"
    
    print("Loading job data...")
    
    # Load job postings (sample 10k for testing)
    jobs_df = pd.read_csv(postings_file, nrows=10000)
    
    # Load companies and salaries
    companies_df = pd.read_csv(companies_file)
    salaries_df = pd.read_csv(salaries_file)
    
    # Merge data
    jobs_df = jobs_df.merge(companies_df, on='company_id', how='left')
    jobs_df = jobs_df.merge(salaries_df, on='job_id', how='left')
    
    # Create job descriptions
    def create_job_description(row):
        parts = []
        if pd.notna(row.get('title')):
            parts.append(f"Job Title: {row['title']}")
        if pd.notna(row.get('name')):
            parts.append(f"Company: {row['name']}")
        if pd.notna(row.get('location')):
            parts.append(f"Location: {row['location']}")
        if pd.notna(row.get('description')):
            parts.append(f"Description: {row['description']}")
        if pd.notna(row.get('requirements')):
            parts.append(f"Requirements: {row['requirements']}")
        if pd.notna(row.get('med_salary')):
            parts.append(f"Salary: ${row['med_salary']:,}")
        return " | ".join(parts)
    
    jobs_df['job_description'] = jobs_df.apply(create_job_description, axis=1)
    
    # Remove jobs without descriptions
    jobs_df = jobs_df.dropna(subset=['job_description'])
    jobs_df = jobs_df[jobs_df['job_description'].str.len() > 50]
    
    print(f"Processing {len(jobs_df)} jobs...")
    
    # Generate embeddings
    job_descriptions = jobs_df['job_description'].tolist()
    embeddings = []
    
    for i, desc in enumerate(job_descriptions):
        if i % 100 == 0:
            print(f"Processed {i}/{len(job_descriptions)} jobs")
        embedding = get_embedding(desc)
        embeddings.append(embedding)
    
    embeddings = np.array(embeddings)
    
    # Build FAISS index
    print("Building FAISS index...")
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings.astype('float32'))
    
    # Save everything
    print("Saving files...")
    os.makedirs("data", exist_ok=True)
    np.save(embeddings_file, embeddings)
    faiss.write_index(index, index_file)
    jobs_df.to_csv(processed_jobs_file, index=False)
    
    print(f"✅ Saved {len(jobs_df)} job embeddings to {embeddings_file}")
    print(f"✅ Saved FAISS index to {index_file}")
    print(f"✅ Saved processed jobs to {processed_jobs_file}")

def load_job_data():
    """Load precomputed job data"""
    processed_jobs_file = "data/processed_jobs.csv"
    embeddings_file = "data/job_embeddings.npy"
    index_file = "data/jobs.index"
    
    if not all(os.path.exists(f) for f in [processed_jobs_file, embeddings_file, index_file]):
        print("Precomputed data not found. Running precomputation...")
        precompute_job_embeddings()
    
    jobs_df = pd.read_csv(processed_jobs_file)
    embeddings = np.load(embeddings_file)
    index = faiss.read_index(index_file)
    
    return jobs_df, embeddings, index

def find_similar_jobs(query_text, top_k=10):
    """Find similar jobs for given text"""
    jobs_df, embeddings, index = load_job_data()
    
    # Get query embedding
    query_embedding = get_embedding(query_text)
    query_embedding = query_embedding.reshape(1, -1).astype('float32')
    
    # Search
    distances, indices = index.search(query_embedding, top_k)
    
    # Format results
    results = []
    for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
        job = jobs_df.iloc[idx]
        similarity_score = 1 / (1 + distance)
        
        # Convert numpy types to native Python types
        def convert_numpy_types(value):
            if hasattr(value, 'item'):  # numpy scalar
                return value.item()
            elif hasattr(value, 'tolist'):  # numpy array
                return value.tolist()
            elif value is None or pd.isna(value):
                return None
            else:
                return value
        
        results.append({
            "rank": i + 1,
            "job_id": convert_numpy_types(job.get('job_id')),
            "title": convert_numpy_types(job.get('title')),
            "company": convert_numpy_types(job.get('name')),
            "location": convert_numpy_types(job.get('location')),
            "description": str(job.get('job_description', ''))[:500] + "...",
            "salary": convert_numpy_types(job.get('med_salary')),
            "similarity_score": float(similarity_score)
        })
    
    return results

if __name__ == "__main__":
    precompute_job_embeddings()