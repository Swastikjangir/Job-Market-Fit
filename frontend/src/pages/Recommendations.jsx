import React, { useState, useEffect } from 'react';
import JobCard from '../components/JobCard';

const Recommendations = ({ recommendations = [] }) => {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    // Use recommendations passed as props first, then check localStorage
    if (recommendations && recommendations.length > 0) {
      setJobs(recommendations);
    } else {
      const savedRecommendations = localStorage.getItem('recommendations');
      if (savedRecommendations) {
        setJobs(JSON.parse(savedRecommendations));
      }
    }
  }, [recommendations]);

  const handleGetRecommendations = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('http://localhost:8000/recommend-jobs', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          resume_text: "Software Engineer with 5 years experience in Python, React, and machine learning",
          top_k: 10
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to get recommendations');
      }

      const result = await response.json();
      setJobs(result.recommendations || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h1 className="text-3xl font-bold text-center mb-8">Job Recommendations</h1>
      
      <div className="text-center mb-8">
        <button
          onClick={handleGetRecommendations}
          disabled={loading}
          className="bg-blue-600 text-white px-6 py-3 rounded hover:bg-blue-700 disabled:bg-gray-400"
        >
          {loading ? 'Loading...' : 'Get Sample Recommendations'}
        </button>
      </div>

      {error && (
        <div className="mb-4 p-3 bg-red-100 text-red-700 rounded">
          {error}
        </div>
      )}

      {jobs.length > 0 && (
        <div>
          <h2 className="text-xl font-semibold mb-4">Found {jobs.length} jobs:</h2>
          {jobs.map((job, index) => (
            <JobCard key={index} job={job} />
          ))}
        </div>
      )}

      {!loading && jobs.length === 0 && !error && (
        <div className="text-center py-12">
          <p className="text-gray-600">No recommendations yet. Click the button above to get started.</p>
        </div>
      )}
    </div>
  );
};

export default Recommendations;
