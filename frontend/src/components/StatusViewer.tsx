import React from 'react';
import { FileStatus, downloadFile, cleanupFile } from '../services/api';
import ProgressBar from './ProgressBar';

interface StatusViewerProps {
  status: FileStatus | null;
  onClear: () => void;
}

export const StatusViewer: React.FC<StatusViewerProps> = ({ status, onClear }) => {
  const [downloading, setDownloading] = React.useState(false);
  const [cleaning, setCleaning] = React.useState(false);

  if (!status) {
    return null;
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'uploaded':
        return 'bg-blue-100 text-blue-800';
      case 'processing':
        return 'bg-yellow-100 text-yellow-800';
      case 'completed':
        return 'bg-green-100 text-green-800';
      case 'failed':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'uploaded':
        return '📤';
      case 'processing':
        return '⚙️';
      case 'completed':
        return '✅';
      case 'failed':
        return '❌';
      default:
        return '❓';
    }
  };

  const handleDownload = async () => {
    if (!status.download_url) return;
    
    setDownloading(true);
    try {
      const blob = await downloadFile(status.file_id);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `processed_${status.filename}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error) {
      alert('Failed to download file');
    } finally {
      setDownloading(false);
    }
  };

  const handleCleanup = async () => {
    setCleaning(true);
    try {
      await cleanupFile(status.file_id);
      onClear();
    } catch (error) {
      alert('Failed to cleanup file');
    } finally {
      setCleaning(false);
    }
  };

  return (
    <div className="w-full max-w-md mx-auto mt-8">
      <div className="bg-white rounded-lg shadow-lg p-6">
        {/* Header */}
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-gray-900">Processing Status</h2>
          <span className="text-2xl">{getStatusIcon(status.status)}</span>
        </div>

        {/* Filename */}
        <div className="mb-4">
          <p className="text-sm text-gray-500">File</p>
          <p className="text-gray-900 font-medium truncate">{status.filename}</p>
        </div>

        {/* Status Badge */}
        <div className="mb-4">
          <span className={`inline-block px-3 py-1 rounded-full text-sm font-semibold ${getStatusColor(status.status)}`}>
            {status.status.charAt(0).toUpperCase() + status.status.slice(1)}
          </span>
        </div>

        {/* Progress Bar */}
        {(status.status === 'processing' || status.status === 'uploaded') && (
          <div className="mb-4">
            <ProgressBar progress={status.progress} label="Processing Progress" />
          </div>
        )}

        {/* Stats */}
        <div className="grid grid-cols-2 gap-4 mb-4">
          <div className="bg-gray-50 p-3 rounded">
            <p className="text-sm text-gray-500">Processed Rows</p>
            <p className="text-lg font-bold text-gray-900">{status.processed_rows.toLocaleString()}</p>
          </div>
          {status.total_rows && (
            <div className="bg-gray-50 p-3 rounded">
              <p className="text-sm text-gray-500">Total Rows</p>
              <p className="text-lg font-bold text-gray-900">{status.total_rows.toLocaleString()}</p>
            </div>
          )}
        </div>

        {/* Error Message */}
        {status.error_message && (
          <div className="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded">
            <p className="text-sm font-semibold">Error</p>
            <p className="text-sm">{status.error_message}</p>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex gap-3">
          {status.status === 'completed' && status.download_url && (
            <button
              onClick={handleDownload}
              disabled={downloading}
              className="flex-1 bg-green-500 hover:bg-green-600 disabled:bg-gray-400 text-white font-bold py-2 px-4 rounded transition"
            >
              {downloading ? 'Downloading...' : '📥 Download'}
            </button>
          )}
          <button
            onClick={handleCleanup}
            disabled={cleaning}
            className="flex-1 bg-gray-300 hover:bg-gray-400 disabled:bg-gray-300 text-gray-800 font-bold py-2 px-4 rounded transition"
          >
            {cleaning ? 'Clearing...' : '🗑️ Clear'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default StatusViewer;
