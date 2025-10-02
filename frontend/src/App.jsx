import React, { useState } from 'react';
import UploadResume from './pages/UploadResume';
import Recommendations from './pages/Recommendations';

function App() {
  const [currentPage, setCurrentPage] = useState('home');
  const [recommendations, setRecommendations] = useState([]);

  const handleResumeUploaded = (data) => {
    setRecommendations(data.recommendations || []);
    setCurrentPage('recommendations');
  };

  const renderPage = () => {
    switch (currentPage) {
      case 'upload':
        return <UploadResume onResumeUploaded={handleResumeUploaded} />;
      case 'recommendations':
        return <Recommendations recommendations={recommendations} />;
      default:
        return (
          <div className="max-w-4xl mx-auto p-6">
            <div className="text-center mb-12">
              <h1 className="text-4xl font-bold text-gray-900 mb-6">
                Job Market Fit Engine
              </h1>
              <p className="text-xl text-gray-600 mb-8">
                Upload your resume and get AI-powered job recommendations
              </p>
              
              <div className="flex justify-center space-x-4">
                <button
                  onClick={() => setCurrentPage('upload')}
                  className="bg-blue-600 text-white px-8 py-3 rounded hover:bg-blue-700"
                >
                  Upload Resume
                </button>
                <button
                  onClick={() => setCurrentPage('recommendations')}
                  className="bg-gray-600 text-white px-8 py-3 rounded hover:bg-gray-700"
                >
                  View Recommendations
                </button>
              </div>
            </div>
          </div>
        );
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex justify-between items-center">
            <h1 className="text-xl font-bold text-blue-600">
              Job Market Fit Engine
            </h1>
            <div className="flex space-x-4">
              <button
                onClick={() => setCurrentPage('home')}
                className="text-gray-700 hover:text-blue-600"
              >
                Home
              </button>
              <button
                onClick={() => setCurrentPage('upload')}
                className="text-gray-700 hover:text-blue-600"
              >
                Upload Resume
              </button>
              <button
                onClick={() => setCurrentPage('recommendations')}
                className="text-gray-700 hover:text-blue-600"
              >
                Recommendations
              </button>
            </div>
          </div>
        </div>
      </nav>
      
      <main className="py-8">
        {renderPage()}
      </main>
    </div>
  );
}

export default App;
