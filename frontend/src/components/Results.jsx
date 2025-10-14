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
    <div className="max-w-6xl mx-auto space-y-8">
      {/* Match Score Hero */}
      <div className={`${getScoreBgColor(results.resume_match.match_score)} rounded-2xl p-8 md:p-12 text-center shadow-lg border`}>
        <h2 className="text-2xl md:text-3xl font-bold text-gray-800 mb-4">Match Score</h2>
        <div className={`text-6xl md:text-8xl font-bold ${getScoreColor(results.resume_match.match_score)} mb-4`}>
          {results.resume_match.match_score}%
        </div>
        <p className="text-lg md:text-xl text-gray-700 font-medium">
          {results.resume_match.match_score >= 80 && "Excellent match! You're a strong candidate."}
          {results.resume_match.match_score >= 60 && results.resume_match.match_score < 80 && "Good match with room for improvement."}
          {results.resume_match.match_score < 60 && "Consider strengthening your application."}
        </p>
      </div>

      {/* Job Analysis */}
      <div className="bg-white rounded-2xl shadow-lg p-6 md:p-8 border border-gray-100">
        <h3 className="text-2xl md:text-3xl font-bold text-gray-800 mb-6 flex items-center justify-center gap-3">
          <FiCheckCircle className="text-blue-600 text-2xl md:text-3xl" />
          Job Analysis
        </h3>

        <div className="grid md:grid-cols-2 gap-6">
          <div className="bg-gray-50 rounded-xl p-6 border border-gray-200">
            <h4 className="font-bold text-lg text-gray-800 mb-4">Required Skills</h4>
            <div className="flex flex-wrap gap-2">
              {results.job_analysis.required_skills.map((skill, idx) => (
                <span key={idx} className="bg-blue-100 text-blue-800 px-3 py-2 rounded-lg text-sm font-medium">
                  {skill}
                </span>
              ))}
            </div>
          </div>

          <div className="bg-gray-50 rounded-xl p-6 border border-gray-200">
            <h4 className="font-bold text-lg text-gray-800 mb-4">Experience Level</h4>
            <span className="bg-purple-100 text-purple-800 px-4 py-2 rounded-lg inline-block text-base font-bold">
              {results.job_analysis.experience_level}
            </span>
          </div>

          {results.job_analysis.red_flags.length > 0 && (
            <div className="md:col-span-2 bg-gray-50 rounded-xl p-6 border border-gray-200">
              <h4 className="font-bold text-lg text-gray-800 mb-4 flex items-center gap-2">
                <FiAlertCircle className="text-red-600 text-xl" />
                Red Flags
              </h4>
              <ul className="space-y-3">
                {results.job_analysis.red_flags.map((flag, idx) => (
                  <li key={idx} className="text-red-700 text-sm flex items-start gap-3 bg-red-50 p-3 rounded-lg border border-red-200">
                    <FiX className="mt-0.5 flex-shrink-0 text-lg" />
                    <span>{flag}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          <div className="md:col-span-2 bg-gray-50 rounded-xl p-6 border border-gray-200">
            <h4 className="font-bold text-lg text-gray-800 mb-4">Company Culture</h4>
            <p className="text-gray-700 text-sm leading-relaxed">{results.job_analysis.company_culture}</p>
          </div>
        </div>
      </div>

      {/* Resume Match */}
      <div className="bg-white rounded-2xl shadow-lg p-6 md:p-8 border border-gray-100">
        <h3 className="text-2xl md:text-3xl font-bold text-gray-800 mb-6 text-center">Resume Match Analysis</h3>

        <div className="grid md:grid-cols-2 gap-6">
          <div className="bg-gray-50 rounded-xl p-6 border border-gray-200">
            <h4 className="font-bold text-lg text-green-800 mb-4 flex items-center gap-2">
              <FiCheckCircle className="text-xl" />
              Skills You Have
            </h4>
            <ul className="space-y-3">
              {results.resume_match.skills_matched.map((skill, idx) => (
                <li key={idx} className="text-green-700 text-sm flex items-center gap-3 bg-green-50 p-3 rounded-lg border border-green-200">
                  <FiCheck className="flex-shrink-0 text-lg" />
                  {skill}
                </li>
              ))}
            </ul>
          </div>

          <div className="bg-gray-50 rounded-xl p-6 border border-gray-200">
            <h4 className="font-bold text-lg text-red-800 mb-4 flex items-center gap-2">
              <FiX className="text-xl" />
              Skills to Develop
            </h4>
            <ul className="space-y-3">
              {results.resume_match.skills_missing.map((skill, idx) => (
                <li key={idx} className="text-red-700 text-sm flex items-center gap-3 bg-red-50 p-3 rounded-lg border border-red-200">
                  <FiX className="flex-shrink-0 text-lg" />
                  {skill}
                </li>
              ))}
            </ul>
          </div>

          <div className="md:col-span-2 bg-gray-50 rounded-xl p-6 border border-gray-200">
            <h4 className="font-bold text-lg text-gray-800 mb-4">Your Strengths for This Role</h4>
            <ul className="space-y-3">
              {results.resume_match.strengths.map((strength, idx) => (
                <li key={idx} className="text-gray-800 text-sm bg-green-50 p-4 rounded-lg border-l-4 border-green-500">
                  {strength}
                </li>
              ))}
            </ul>
          </div>

          <div className="md:col-span-2 bg-gray-50 rounded-xl p-6 border border-gray-200">
            <h4 className="font-bold text-lg text-gray-800 mb-4">Projects to Highlight</h4>
            <ul className="space-y-3">
              {results.resume_match.projects_to_highlight.map((project, idx) => (
                <li key={idx} className="text-gray-800 text-sm bg-blue-50 p-4 rounded-lg border-l-4 border-blue-500">
                  {project}
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      {/* Cover Letter */}
      <div className="bg-white rounded-2xl shadow-lg p-6 md:p-8 border border-gray-100">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-6">
          <h3 className="text-2xl md:text-3xl font-bold text-gray-800">Cover Letter</h3>
          <button
            onClick={() => copyToClipboard(results.application_materials.cover_letter, 'cover_letter')}
            className="flex items-center gap-2 bg-gradient-to-r from-blue-600 to-blue-700 text-white px-6 py-3 rounded-lg hover:from-blue-700 hover:to-blue-800 transition-all font-semibold text-sm shadow-md hover:shadow-lg transform hover:scale-105"
          >
            {copiedSection === 'cover_letter' ? (
              <>
                <FiCheck className="text-lg" /> Copied!
              </>
            ) : (
              <>
                <FiCopy className="text-lg" /> Copy to Clipboard
              </>
            )}
          </button>
        </div>
        <div className="bg-gray-50 p-6 rounded-lg whitespace-pre-wrap text-sm leading-relaxed text-gray-800 border border-gray-200">
          {results.application_materials.cover_letter}
        </div>
      </div>

      {/* Resume Suggestions */}
      <div className="bg-white rounded-2xl shadow-lg p-6 md:p-8 border border-gray-100">
        <h3 className="text-2xl md:text-3xl font-bold text-gray-800 mb-6 text-center">Resume Suggestions</h3>
        <ul className="space-y-4">
          {results.application_materials.resume_suggestions.map((suggestion, idx) => (
            <li key={idx} className="flex items-start gap-4 bg-yellow-50 p-4 rounded-lg border-l-4 border-yellow-500">
              <span className="bg-yellow-600 text-white w-7 h-7 rounded-full flex items-center justify-center flex-shrink-0 text-sm font-bold">
                {idx + 1}
              </span>
              <span className="text-gray-800 text-sm leading-relaxed">{suggestion}</span>
            </li>
          ))}
        </ul>
      </div>

      {/* Follow-up Email */}
      <div className="bg-white rounded-2xl shadow-lg p-6 md:p-8 border border-gray-100">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-6">
          <h3 className="text-2xl md:text-3xl font-bold text-gray-800">Follow-up Email Template</h3>
          <button
            onClick={() => copyToClipboard(results.application_materials.follow_up_email, 'follow_up')}
            className="flex items-center gap-2 bg-gradient-to-r from-blue-600 to-blue-700 text-white px-6 py-3 rounded-lg hover:from-blue-700 hover:to-blue-800 transition-all font-semibold text-sm shadow-md hover:shadow-lg transform hover:scale-105"
          >
            {copiedSection === 'follow_up' ? (
              <>
                <FiCheck className="text-lg" /> Copied!
              </>
            ) : (
              <>
                <FiCopy className="text-lg" /> Copy to Clipboard
              </>
            )}
          </button>
        </div>
        <div className="bg-gray-50 p-6 rounded-lg whitespace-pre-wrap text-sm leading-relaxed text-gray-800 border border-gray-200">
          {results.application_materials.follow_up_email}
        </div>
      </div>

      {/* Processing Time */}
      <div className="text-center text-gray-500 text-sm font-medium py-4">
        ⚡ Analysis completed in {results.processing_time.toFixed(2)} seconds
      </div>
    </div>
  );
};

export default Results;
