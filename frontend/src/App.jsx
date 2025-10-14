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
      <header className="bg-white shadow-lg border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 sm:px-8 lg:px-12 py-16">
          <div className="text-center space-y-6">
            <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold text-gray-900 leading-tight">
              Job Application AI Agent
            </h1>
            <p className="text-lg md:text-xl text-gray-600 max-w-3xl mx-auto leading-relaxed">
              Analyze job descriptions and generate tailored applications with AI
            </p>
            <div className="flex justify-center pt-6">
              <div className="bg-gradient-to-r from-blue-100 to-purple-100 text-blue-800 px-8 py-4 rounded-xl font-semibold text-lg shadow-sm">
                Powered by GPT-3.5-Turbo
              </div>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-6 sm:px-8 lg:px-12 py-24">
        {/* Input Form */}
        <div className="bg-white">
          <form onSubmit={handleSubmit} className="space-y-16">
            {/* Job Description Section */}
            <div className="space-y-4 text-center">
              <div>
                <h2 className="text-2xl font-bold text-gray-900 mb-2">Job Description</h2>
                <p className="text-gray-600">Paste the complete job description you want to analyze</p>
              </div>
              <textarea
                id="job-description"
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder="Paste the full job description here (minimum 50 characters)...&#10;&#10;Example:&#10;Senior Software Engineer&#10;Company XYZ&#10;&#10;We are seeking an experienced engineer with skills in..."
                className="w-full h-[250px] px-4 py-3 text-base border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all resize-none"
                disabled={loading}
              />
              <p className="text-sm text-gray-500">
                {jobDescription.length} characters {jobDescription.length >= 50 ? '✓' : `(${50 - jobDescription.length} more needed)`}
              </p>
            </div>

            {/* CV Upload Section */}
            <div className="space-y-4 text-center">
              <div>
                <h2 className="text-2xl font-bold text-gray-900 mb-2">Your CV/Resume</h2>
                <p className="text-gray-600">Upload your CV in PDF format for analysis</p>
              </div>

              <div
                className={`relative border-2 border-dashed rounded-lg p-12 text-center transition-all ${
                  dragActive
                    ? 'border-blue-500 bg-blue-50'
                    : 'border-gray-300 hover:border-gray-400 hover:bg-gray-50'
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
                  <div className="flex flex-col items-center justify-center gap-4">
                    <div className="bg-green-100 p-4 rounded-full">
                      <FiUpload className="text-green-600 text-3xl" />
                    </div>
                    <div className="text-center">
                      <p className="font-bold text-lg text-gray-900 mb-1">{cvFile.name}</p>
                      <p className="text-sm text-gray-600">
                        {(cvFile.size / 1024 / 1024).toFixed(2)} MB • PDF Document ✓
                      </p>
                    </div>
                  </div>
                ) : (
                  <div>
                    <FiUpload className="text-gray-400 text-5xl mx-auto mb-4" />
                    <p className="text-lg text-gray-800 font-semibold mb-2">
                      Drop your PDF here or click to browse
                    </p>
                    <p className="text-sm text-gray-500">
                      Supports PDF files up to 10MB
                    </p>
                  </div>
                )}
              </div>
            </div>

            {/* Error Message */}
            {error && (
              <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-start gap-3 text-center justify-center">
                <FiAlertCircle className="text-red-600 text-xl flex-shrink-0 mt-0.5" />
                <div>
                  <p className="text-red-900 font-semibold">Error</p>
                  <p className="text-red-700 text-sm mt-1">{error}</p>
                </div>
              </div>
            )}

            {/* Action Button */}
            <div className="pt-8 text-center">
              <button
                type="submit"
                disabled={loading}
                className={`inline-flex items-center justify-center bg-blue-600 text-white py-4 px-10 rounded-lg font-semibold text-lg shadow-lg transition-all transform ${
                  loading
                    ? 'opacity-50 cursor-not-allowed'
                    : 'hover:bg-blue-700 hover:shadow-xl hover:scale-105 active:scale-95'
                }`}
              >
                {loading ? (
                  <>
                    <FiLoader className="animate-spin text-xl mr-3" />
                    Analyzing... (15-30s)
                  </>
                ) : (
                  'Analyze Application'
                )}
              </button>

              {(jobDescription || cvFile || results) && !loading && (
                <button
                  type="button"
                  onClick={handleReset}
                  className="ml-4 inline-flex items-center justify-center px-6 py-3 border border-gray-300 text-gray-700 rounded-lg font-semibold text-lg hover:bg-gray-50 transition-all"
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
          <div className="max-w-4xl mx-auto px-6 sm:px-8 lg:px-12 py-24">
            <div className="bg-white rounded-2xl shadow-lg border border-gray-100 p-12 text-center">
              {/* Main Loading Animation */}
              <div className="mb-8">
                <div className="relative w-20 h-20 mx-auto mb-6">
                  <div className="absolute inset-0 border-4 border-blue-200 rounded-full"></div>
                  <div className="absolute inset-0 border-4 border-blue-600 rounded-full border-t-transparent animate-spin"></div>
                </div>
                <h3 className="text-2xl font-bold text-gray-900 mb-3">
                  Analyzing Your Application
                </h3>
                <p className="text-gray-600 text-lg">
                  Our AI agents are working hard to create your personalized package...
                </p>
              </div>

              {/* Progress Steps */}
              <div className="max-w-md mx-auto space-y-4">
                <div className="flex items-center gap-4 p-4 bg-blue-50 rounded-lg border border-blue-200">
                  <div className="w-3 h-3 bg-blue-600 rounded-full animate-pulse"></div>
                  <span className="text-gray-800 font-medium">Agent 1: Analyzing job requirements</span>
                </div>
                <div className="flex items-center gap-4 p-4 bg-gray-50 rounded-lg border border-gray-200">
                  <div className="w-3 h-3 bg-gray-400 rounded-full animate-pulse" style={{ animationDelay: '0.5s' }}></div>
                  <span className="text-gray-600 font-medium">Agent 2: Matching your experience</span>
                </div>
                <div className="flex items-center gap-4 p-4 bg-gray-50 rounded-lg border border-gray-200">
                  <div className="w-3 h-3 bg-gray-400 rounded-full animate-pulse" style={{ animationDelay: '1s' }}></div>
                  <span className="text-gray-600 font-medium">Agent 3: Generating application materials</span>
                </div>
              </div>

              {/* Estimated Time */}
              <div className="mt-8 p-4 bg-yellow-50 rounded-lg border border-yellow-200">
                <p className="text-yellow-800 font-medium">
                  ⏱️ Estimated time: 15-30 seconds
                </p>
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
              Built with LangGraph, FastAPI, and OpenAI GPT-3.5-Turbo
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
