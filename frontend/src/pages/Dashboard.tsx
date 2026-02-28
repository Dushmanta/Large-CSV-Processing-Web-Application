import React, { useEffect, useState } from 'react';
import { FileStatus, getFileStatus } from '../services/api';
import FileUpload from '../components/FileUpload';
import StatusViewer from '../components/StatusViewer';

export const Dashboard: React.FC = () => {
  const [currentFileId, setCurrentFileId] = useState<string | null>(null);
  const [status, setStatus] = useState<FileStatus | null>(null);

  // Poll for status updates
  useEffect(() => {
    if (!currentFileId) {
      return;
    }

    const pollInterval = setInterval(async () => {
      try {
        const fileStatus = await getFileStatus(currentFileId);
        setStatus(fileStatus);

        // Stop polling if processing is complete or failed
        if (fileStatus.status === 'completed' || fileStatus.status === 'failed') {
          clearInterval(pollInterval);
        }
      } catch (error) {
        console.error('Failed to get file status:', error);
      }
    }, 2000); // Poll every 2 seconds

    return () => clearInterval(pollInterval);
  }, [currentFileId]);

  const handleFileSelected = (fileId: string) => {
    setCurrentFileId(fileId);
    setStatus(null); // Reset status
  };

  const handleClear = () => {
    setCurrentFileId(null);
    setStatus(null);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 py-12 px-4">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">📊 CSV Processor</h1>
          <p className="text-lg text-gray-600">
            Upload large CSV files and process them efficiently
          </p>
        </div>

        {/* Main Content */}
        <div className="bg-white rounded-lg shadow-xl p-8">
          {!currentFileId ? (
            <FileUpload onFileSelected={handleFileSelected} isProcessing={false} />
          ) : (
            <div>
              <div className="mb-8">
                <button
                  onClick={handleClear}
                  className="text-sm text-blue-600 hover:text-blue-800 underline mb-4 flex items-center gap-2"
                >
                  ← Back to Upload
                </button>
              </div>
              <StatusViewer status={status} onClear={handleClear} />
            </div>
          )}
        </div>

        {/* Features Section */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-12">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl mb-2">📤</div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Fast Upload</h3>
            <p className="text-gray-600">Stream upload large CSV files without loading in memory</p>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl mb-2">⚙️</div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Smart Processing</h3>
            <p className="text-gray-600">Process data in chunks for efficient memory usage</p>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <div className="text-3xl mb-2">📊</div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Real-time Tracking</h3>
            <p className="text-gray-600">Monitor processing progress with live status updates</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
