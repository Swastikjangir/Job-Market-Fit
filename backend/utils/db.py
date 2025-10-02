import sqlite3
import pandas as pd
from typing import List, Dict, Any, Optional
import os

class DatabaseManager:
    """SQLite database manager for job market fit engine"""
    
    def __init__(self, db_path: str = "backend/data/job_market.db"):
        self.db_path = db_path
        self.connection = None
    
    def connect(self):
        """Connect to SQLite database"""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row  # Enable dict-like access
            print(f"✅ Connected to database: {self.db_path}")
        except Exception as e:
            print(f"❌ Database connection error: {str(e)}")
            raise e
    
    def disconnect(self):
        """Disconnect from database"""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def create_tables(self):
        """Create necessary database tables"""
        if not self.connection:
            raise RuntimeError("Database not connected")
        
        cursor = self.connection.cursor()
        
        # User profiles table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                resume_text TEXT,
                embedding BLOB,
                psychometric_profile JSON,
                preferences JSON
            )
        """)
        
        # Job recommendations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS job_recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                job_id TEXT,
                job_title TEXT,
                company TEXT,
                location TEXT,
                similarity_score REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user_profiles (id)
            )
        """)
        
        # User feedback table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                job_id TEXT,
                feedback_type TEXT CHECK(feedback_type IN ('like', 'dislike', 'applied', 'interview')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user_profiles (id)
            )
        """)
        
        self.connection.commit()
        print("✅ Database tables created successfully")
    
    def save_user_profile(self, resume_text: str, embedding: bytes, 
                         psychometric_profile: Optional[Dict] = None,
                         preferences: Optional[Dict] = None) -> int:
        """Save user profile to database"""
        if not self.connection:
            raise RuntimeError("Database not connected")
        
        cursor = self.connection.cursor()
        
        cursor.execute("""
            INSERT INTO user_profiles (resume_text, embedding, psychometric_profile, preferences)
            VALUES (?, ?, ?, ?)
        """, (resume_text, embedding, str(psychometric_profile) if psychometric_profile else None,
              str(preferences) if preferences else None))
        
        self.connection.commit()
        return cursor.lastrowid
    
    def save_job_recommendations(self, user_id: int, recommendations: List[Dict[str, Any]]):
        """Save job recommendations to database"""
        if not self.connection:
            raise RuntimeError("Database not connected")
        
        cursor = self.connection.cursor()
        
        for rec in recommendations:
            cursor.execute("""
                INSERT INTO job_recommendations (user_id, job_id, job_title, company, location, similarity_score)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (user_id, rec.get('job_id'), rec.get('title'), rec.get('company'),
                  rec.get('location'), rec.get('similarity_score')))
        
        self.connection.commit()
    
    def save_user_feedback(self, user_id: int, job_id: str, feedback_type: str):
        """Save user feedback for a job"""
        if not self.connection:
            raise RuntimeError("Database not connected")
        
        cursor = self.connection.cursor()
        
        cursor.execute("""
            INSERT INTO user_feedback (user_id, job_id, feedback_type)
            VALUES (?, ?, ?)
        """, (user_id, job_id, feedback_type))
        
        self.connection.commit()
    
    def get_user_profile(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user profile by ID"""
        if not self.connection:
            raise RuntimeError("Database not connected")
        
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM user_profiles WHERE id = ?", (user_id,))
        
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None
    
    def get_user_recommendations(self, user_id: int, limit: int = 50) -> List[Dict[str, Any]]:
        """Get job recommendations for a user"""
        if not self.connection:
            raise RuntimeError("Database not connected")
        
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT * FROM job_recommendations 
            WHERE user_id = ? 
            ORDER BY similarity_score DESC 
            LIMIT ?
        """, (user_id, limit))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_user_feedback(self, user_id: int) -> List[Dict[str, Any]]:
        """Get user feedback history"""
        if not self.connection:
            raise RuntimeError("Database not connected")
        
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM user_feedback WHERE user_id = ?", (user_id,))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        if not self.connection:
            raise RuntimeError("Database not connected")
        
        cursor = self.connection.cursor()
        
        stats = {}
        
        # Count users
        cursor.execute("SELECT COUNT(*) FROM user_profiles")
        stats['total_users'] = cursor.fetchone()[0]
        
        # Count recommendations
        cursor.execute("SELECT COUNT(*) FROM job_recommendations")
        stats['total_recommendations'] = cursor.fetchone()[0]
        
        # Count feedback
        cursor.execute("SELECT COUNT(*) FROM user_feedback")
        stats['total_feedback'] = cursor.fetchone()[0]
        
        # Feedback breakdown
        cursor.execute("""
            SELECT feedback_type, COUNT(*) 
            FROM user_feedback 
            GROUP BY feedback_type
        """)
        stats['feedback_breakdown'] = dict(cursor.fetchall())
        
        return stats
    
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()

