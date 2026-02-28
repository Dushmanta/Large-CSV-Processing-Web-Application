import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

export interface FileStatus {
  file_id: string;
  filename: string;
  status: 'uploaded' | 'processing' | 'completed' | 'failed';
  progress: number;
  processed_rows: number;
  total_rows?: number;
  error_message?: string;
  download_url?: string;
}

export interface UploadResponse {
  file_id: string;
  filename: string;
  status: string;
  message: string;
}

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const uploadFile = async (file: File): Promise<UploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  
  return response.data;
};

export const getFileStatus = async (fileId: string): Promise<FileStatus> => {
  const response = await api.get(`/status/${fileId}`);
  return response.data;
};

export const downloadFile = async (fileId: string): Promise<Blob> => {
  const response = await axios.get(`${API_BASE_URL}/download/${fileId}`, {
    responseType: 'blob',
  });
  return response.data;
};

export const cleanupFile = async (fileId: string): Promise<void> => {
  await api.delete(`/cleanup/${fileId}`);
};

export default api;
