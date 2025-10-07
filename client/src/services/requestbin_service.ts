import type { BinUrl, RequestData } from '../types';
import { API_URL } from '../config/env';

const baseUrl = API_URL;

const generateBin = async (): Promise<string> => {
  const response = await fetch(`${baseUrl}/bins/generate`);
  if (!response.ok) {
    throw new Error('Failed to generate bin');
  }
  return response.text();
};

const getAllBins = async (): Promise<BinUrl[]> => {
  const response = await fetch(`${baseUrl}/bins`);
  if (!response.ok) {
    throw new Error('Failed to fetch bins');
  }
  return response.json();
};

const getAllRequests = async (bin_url: BinUrl): Promise<RequestData[]> => {
  const response = await fetch(`${baseUrl}/bins/${bin_url}/requests`);
  if (!response.ok) {
    throw new Error('Failed to fetch requests');
  }
  return response.json();
};

const createBin = async (newBin: BinUrl): Promise<BinUrl> => {
  const response = await fetch(`${baseUrl}/bins`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ url: newBin })
  });
  if (!response.ok) {
    throw new Error('Failed to create bin');
  }
  return response.json();
};

const deleteAllRequests = async (bin_url: BinUrl): Promise<Response> => {
  const response = await fetch(`${baseUrl}/bins/${bin_url}/requests/all`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    throw new Error('Failed to delete requests');
  }
  return response;
};

const deleteBin = async (bin_url: BinUrl): Promise<Response> => {
  const response = await fetch(`${baseUrl}/bins/${bin_url}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    throw new Error('Failed to delete bin');
  }
  return response;
};

export default {
  generateBin,
  getAllBins,
  getAllRequests,
  createBin,
  deleteAllRequests,
  deleteBin
};
