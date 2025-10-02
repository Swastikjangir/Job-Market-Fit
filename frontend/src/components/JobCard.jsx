import React from 'react';

const JobCard = ({ job }) => {
  return (
    <div className="bg-white p-6 rounded-lg shadow mb-4">
      <div className="flex justify-between items-start mb-3">
        <div>
          <h3 className="text-lg font-semibold text-gray-900">{job.title}</h3>
          <p className="text-blue-600 font-medium">{job.company}</p>
          <p className="text-gray-600 text-sm">{job.location}</p>
        </div>
        <span className="bg-green-100 text-green-800 px-2 py-1 rounded text-sm">
          {Math.round(job.similarity_score * 100)}% Match
        </span>
      </div>
      
      <p className="text-gray-700 text-sm mb-4">{job.description}</p>
      
      {job.salary && (
        <p className="text-sm text-gray-600 mb-3">💰 ${job.salary.toLocaleString()}</p>
      )}
      
      <button className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700">
        Apply Now
      </button>
    </div>
  );
};

export default JobCard;
