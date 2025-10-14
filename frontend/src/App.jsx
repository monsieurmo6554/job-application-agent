import React, { useState, useRef } from 'react';
import { FiUpload, FiLoader, FiAlertCircle } from 'react-icons/fi';
import { analyzeApplication } from './services/api';
import Results from './components/Results';

function App() {
  const [jobDescription, setJobDescription] = useState('');
  const [cvFile, setCvFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [results, setResults] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const fileInputRef = useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      if (file.type === 'application/pdf') {
        setCvFile(file);
        setError(null);
      } else {
        setError('Please upload a PDF file');
      }
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      if (file.type === 'application/pdf') {
        setCvFile(file);
        setError(null);
      } else {
        setError('Please upload a PDF file');
      }
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setResults(null);

    // Validation
    if (!jobDescription.trim()) {
      setError('Please enter a job description');
      return;
    }

    if (jobDescription.trim().length < 50) {
      setError('Job description must be at least 50 characters');
      return;
    }

    if (!cvFile) {
      setError('Please upload your CV (PDF format)');
      return;
    }

    setLoading(true);

    try {
      const data = await analyzeApplication(jobDescription, cvFile);
      setResults(data);
      // Scroll to results
      setTimeout(() => {
        document.getElementById('results-section')?.scrollIntoView({
          behavior: 'smooth',
          block: 'start'
        });
      }, 100);
    } catch (err) {
      setError(err.message || 'Failed to analyze application. Please try again.');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setJobDescription('');
    setCvFile(null);
    setResults(null);
    setError(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Header */}
      <header className="bg-white shadow-md border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 sm:px-8 lg:px-12 py-12">
          <div className="text-center space-y-4">
            <h1 className="text-5xl md:text-6xl font-bold text-gray-900">
              Job Application AI Agent
            </h1>
            <p className="text-xl text-gray-600">
              Analyze job descriptions and generate tailored applications with AI
            </p>
            <div className="flex justify-center pt-2">
              <div className="bg-blue-100 text-blue-800 px-6 py-3 rounded-lg font-semibold text-lg">
                Powered by GPT-4
              </div>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 sm:px-8 lg:px-12 py-20">
        {/* Input Form */}
        <div className="bg-white rounded-3xl shadow-2xl p-12 md:p-16 mb-24">
          <form onSubmit={handleSubmit} className="space-y-12">
            {/* Job Description */}
            <div>
              <label htmlFor="job-description" className="block text-2xl font-bold text-gray-800 mb-6 text-center">
                Job Description *
              </label>
              <textarea
                id="job-description"
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder="Paste the full job description here (minimum 50 characters)...&#10;&#10;Example:&#10;Senior Software Engineer&#10;Company XYZ&#10;&#10;We are seeking an experienced engineer with skills in..."
                className="w-full h-72 px-8 py-6 text-lg border-2 border-gray-300 rounded-xl focus:ring-4 focus:ring-blue-300 focus:border-blue-500 transition-all resize-none"
                disabled={loading}
              />
              <p className="text-lg text-gray-600 mt-4 font-medium text-center">
                {jobDescription.length} characters {jobDescription.length >= 50 ? '✓' : `(${50 - jobDescription.length} more needed)`}
              </p>
            </div>

            {/* CV Upload */}
            <div>
              <label className="block text-2xl font-bold text-gray-800 mb-6 text-center">
                Your CV/Resume (PDF) *
              </label>

              <div
                className={`relative border-3 border-dashed rounded-xl p-20 text-center transition-all ${
                  dragActive
                    ? 'border-blue-500 bg-blue-50 scale-105'
                    : 'border-gray-300 hover:border-blue-400 hover:bg-gray-50'
                } ${loading ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
                onClick={() => !loading && fileInputRef.current?.click()}
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf"
                  onChange={handleFileChange}
                  className="hidden"
                  disabled={loading}
                />

                {cvFile ? (
                  <div className="flex flex-col items-center justify-center gap-6">
                    <div className="bg-green-100 p-6 rounded-full">
                      <FiUpload className="text-green-600 text-5xl" />
                    </div>
                    <div className="text-center">
                      <p className="font-bold text-2xl text-gray-900 mb-2">{cvFile.name}</p>
                      <p className="text-lg text-gray-600">
                        {(cvFile.size / 1024 / 1024).toFixed(2)} MB • PDF Document ✓
                      </p>
                    </div>
                  </div>
                ) : (
                  <div>
                    <FiUpload className="text-blue-400 text-7xl mx-auto mb-6" />
                    <p className="text-2xl text-gray-800 font-bold mb-3">
                      Drop your PDF here or click to browse
                    </p>
                    <p className="text-lg text-gray-500">
                      Supports PDF files up to 10MB
                    </p>
                  </div>
                )}
              </div>
            </div>

            {/* Error Message */}
            {error && (
              <div className="bg-red-50 border-2 border-red-300 rounded-xl p-8 flex items-start gap-4 animate-shake justify-center">
                <FiAlertCircle className="text-red-600 text-3xl flex-shrink-0 mt-0.5" />
                <div className="text-center">
                  <p className="text-red-900 font-bold text-xl">Error</p>
                  <p className="text-red-700 text-lg mt-2">{error}</p>
                </div>
              </div>
            )}

            {/* Buttons */}
            <div className="flex flex-col sm:flex-row gap-6 pt-8 justify-center">
              <button
                type="submit"
                disabled={loading}
                className={`flex-1 sm:flex-initial sm:min-w-[350px] flex items-center justify-center gap-3 bg-gradient-to-r from-blue-600 to-blue-700 text-white py-6 px-10 rounded-xl font-bold text-2xl shadow-lg transition-all ${
                  loading
                    ? 'opacity-50 cursor-not-allowed'
                    : 'hover:from-blue-700 hover:to-blue-800 hover:shadow-xl active:scale-95 transform'
                }`}
              >
                {loading ? (
                  <>
                    <FiLoader className="animate-spin text-3xl" />
                    Analyzing... (15-30s)
                  </>
                ) : (
                  <>
                    Analyze Application
                  </>
                )}
              </button>

              {(jobDescription || cvFile || results) && !loading && (
                <button
                  type="button"
                  onClick={handleReset}
                  className="sm:w-auto sm:min-w-[200px] px-10 py-6 border-2 border-gray-300 text-gray-700 rounded-xl font-bold text-xl hover:bg-gray-100 hover:border-gray-400 transition-all"
                >
                  Reset
                </button>
              )}
            </div>
          </form>
        </div>

        {/* Results Section */}
        {results && (
          <div id="results-section" className="animate-fadeIn">
            <div className="mb-8 text-center">
              <h2 className="text-4xl font-bold text-gray-900 mb-3">Analysis Results</h2>
              <p className="text-xl text-gray-600">Here's your personalized application package</p>
            </div>
            <Results results={results} />
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="text-center py-12">
            <FiLoader className="animate-spin text-6xl text-blue-600 mx-auto mb-4" />
            <h3 className="text-xl font-semibold text-gray-800 mb-2">
              Analyzing Your Application
            </h3>
            <p className="text-gray-600">
              Our AI agents are working hard to create your personalized package...
            </p>
            <div className="mt-6 max-w-md mx-auto space-y-2">
              <div className="flex items-center gap-3 text-sm text-gray-600">
                <div className="w-2 h-2 bg-blue-600 rounded-full animate-pulse"></div>
                Analyzing job requirements
              </div>
              <div className="flex items-center gap-3 text-sm text-gray-600">
                <div className="w-2 h-2 bg-blue-600 rounded-full animate-pulse" style={{ animationDelay: '0.2s' }}></div>
                Matching your experience
              </div>
              <div className="flex items-center gap-3 text-sm text-gray-600">
                <div className="w-2 h-2 bg-blue-600 rounded-full animate-pulse" style={{ animationDelay: '0.4s' }}></div>
                Generating application materials
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t mt-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center text-gray-600">
            <p className="mb-2">
              Built with LangGraph, FastAPI, and OpenAI GPT-4
            </p>
            <p className="text-sm">
              by{' '}
              <a
                href="https://github.com/monsieurmo6554"
                target="_blank"
                rel="noopener noreferrer"
                className="text-blue-600 hover:underline"
              >
                Hammed Ogunrinola
              </a>
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
