const DEFAULT_API_URL = import.meta.env.DEV ? 'http://localhost:8000/api/v1' : '/api/v1';
const API_BASE = `${import.meta.env.VITE_API_URL || DEFAULT_API_URL}/reconcile`;

export const runDemoReconciliation = async () => {
  const response = await fetch(`${API_BASE}/demo`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
  });
  if (!response.ok) {
    throw new Error(`Demo failed: ${response.statusText}`);
  }
  return await response.json();
};

export const uploadAndReconcile = async (fileA, fileB, mapping = null, config = null) => {
  const formData = new FormData();
  formData.append('file_a', fileA);
  formData.append('file_b', fileB);

  if (mapping) {
    formData.append('mapping', JSON.stringify(mapping));
  }
  if (config) {
    formData.append('config', JSON.stringify(config));
  }

  const response = await fetch(`${API_BASE}/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const errData = await response.json().catch(() => ({}));
    throw new Error(errData.detail || `Upload failed: ${response.statusText}`);
  }

  return await response.json();
};

export const checkHealth = async () => {
  try {
    const res = await fetch(`${API_BASE}/health`);
    return res.ok;
  } catch {
    return false;
  }
};
