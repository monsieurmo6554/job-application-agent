import React, { useState } from 'react';
import { FiCopy, FiCheck, FiAlertCircle, FiCheckCircle, FiX } from 'react-icons/fi';

const Results = ({ results }) => {
  const [copiedSection, setCopiedSection] = useState(null);

  const copyToClipboard = (text, section) => {
    navigator.clipboard.writeText(text);
    setCopiedSection(section);
    setTimeout(() => setCopiedSection(null), 2000);
  };

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreBgColor = (score) => {
    if (score >= 80) return 'bg-green-100';
    if (score >= 60) return 'bg-yellow-100';
    return 'bg-red-100';
  };

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Match Score Hero */}
      <div className={`${getScoreBgColor(results.resume_match.match_score)} rounded-2xl p-8 text-center`}>
        <h2 className="text-2xl font-bold text-gray-800 mb-2">Match Score</h2>
        <div className={`text-6xl font-bold ${getScoreColor(results.resume_match.match_score)}`}>
          {results.resume_match.match_score}%
        </div>
        <p className="text-gray-600 mt-2">
          {results.resume_match.match_score >= 80 && "Excellent match! You're a strong candidate."}
          {results.resume_match.match_score >= 60 && results.resume_match.match_score < 80 && "Good match with room for improvement."}
          {results.resume_match.match_score < 60 && "Consider strengthening your application."}
        </p>
      </div>

      {/* Job Analysis */}
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
          <FiCheckCircle className="text-blue-600" />
          Job Analysis
        </h3>

        <div className="grid md:grid-cols-2 gap-6">
          <div>
            <h4 className="font-semibold text-gray-700 mb-2">Required Skills</h4>
            <div className="flex flex-wrap gap-2">
              {results.job_analysis.required_skills.map((skill, idx) => (
                <span key={idx} className="bg-blue-100 text-blue-800 px-3 py-1 rounded-full text-sm">
                  {skill}
                </span>
              ))}
            </div>
          </div>

          <div>
            <h4 className="font-semibold text-gray-700 mb-2">Experience Level</h4>
            <span className="bg-purple-100 text-purple-800 px-4 py-2 rounded-lg inline-block">
              {results.job_analysis.experience_level}
            </span>
          </div>

          {results.job_analysis.red_flags.length > 0 && (
            <div className="md:col-span-2">
              <h4 className="font-semibold text-gray-700 mb-2 flex items-center gap-2">
                <FiAlertCircle className="text-red-600" />
                Red Flags
              </h4>
              <ul className="space-y-1">
                {results.job_analysis.red_flags.map((flag, idx) => (
                  <li key={idx} className="text-red-600 text-sm flex items-start gap-2">
                    <FiX className="mt-1 flex-shrink-0" />
                    <span>{flag}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          <div className="md:col-span-2">
            <h4 className="font-semibold text-gray-700 mb-2">Company Culture</h4>
            <p className="text-gray-600">{results.job_analysis.company_culture}</p>
          </div>
        </div>
      </div>

      {/* Resume Match */}
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4">Resume Match Analysis</h3>

        <div className="grid md:grid-cols-2 gap-6">
          <div>
            <h4 className="font-semibold text-green-700 mb-2 flex items-center gap-2">
              <FiCheckCircle />
              Skills You Have
            </h4>
            <ul className="space-y-1">
              {results.resume_match.skills_matched.map((skill, idx) => (
                <li key={idx} className="text-green-600 text-sm flex items-center gap-2">
                  <FiCheck className="flex-shrink-0" />
                  {skill}
                </li>
              ))}
            </ul>
          </div>

          <div>
            <h4 className="font-semibold text-red-700 mb-2 flex items-center gap-2">
              <FiX />
              Skills to Develop
            </h4>
            <ul className="space-y-1">
              {results.resume_match.skills_missing.map((skill, idx) => (
                <li key={idx} className="text-red-600 text-sm flex items-center gap-2">
                  <FiX className="flex-shrink-0" />
                  {skill}
                </li>
              ))}
            </ul>
          </div>

          <div className="md:col-span-2">
            <h4 className="font-semibold text-gray-700 mb-2">Your Strengths for This Role</h4>
            <ul className="space-y-2">
              {results.resume_match.strengths.map((strength, idx) => (
                <li key={idx} className="text-gray-700 bg-green-50 p-3 rounded-lg">
                  {strength}
                </li>
              ))}
            </ul>
          </div>

          <div className="md:col-span-2">
            <h4 className="font-semibold text-gray-700 mb-2">Projects to Highlight</h4>
            <ul className="space-y-2">
              {results.resume_match.projects_to_highlight.map((project, idx) => (
                <li key={idx} className="text-gray-700 bg-blue-50 p-3 rounded-lg">
                  {project}
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      {/* Cover Letter */}
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-xl font-bold text-gray-800">Cover Letter</h3>
          <button
            onClick={() => copyToClipboard(results.application_materials.cover_letter, 'cover_letter')}
            className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition"
          >
            {copiedSection === 'cover_letter' ? (
              <>
                <FiCheck /> Copied!
              </>
            ) : (
              <>
                <FiCopy /> Copy
              </>
            )}
          </button>
        </div>
        <div className="bg-gray-50 p-6 rounded-lg whitespace-pre-wrap">
          {results.application_materials.cover_letter}
        </div>
      </div>

      {/* Resume Suggestions */}
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4">Resume Suggestions</h3>
        <ul className="space-y-3">
          {results.application_materials.resume_suggestions.map((suggestion, idx) => (
            <li key={idx} className="flex items-start gap-3 bg-yellow-50 p-4 rounded-lg">
              <span className="bg-yellow-600 text-white w-6 h-6 rounded-full flex items-center justify-center flex-shrink-0 text-sm font-bold">
                {idx + 1}
              </span>
              <span className="text-gray-700">{suggestion}</span>
            </li>
          ))}
        </ul>
      </div>

      {/* Follow-up Email */}
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-xl font-bold text-gray-800">Follow-up Email Template</h3>
          <button
            onClick={() => copyToClipboard(results.application_materials.follow_up_email, 'follow_up')}
            className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition"
          >
            {copiedSection === 'follow_up' ? (
              <>
                <FiCheck /> Copied!
              </>
            ) : (
              <>
                <FiCopy /> Copy
              </>
            )}
          </button>
        </div>
        <div className="bg-gray-50 p-6 rounded-lg whitespace-pre-wrap">
          {results.application_materials.follow_up_email}
        </div>
      </div>

      {/* Processing Time */}
      <div className="text-center text-gray-500 text-sm">
        Analysis completed in {results.processing_time.toFixed(2)} seconds
      </div>
    </div>
  );
};

export default Results;
