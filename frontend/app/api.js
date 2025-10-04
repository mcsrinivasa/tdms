const DEFAULT_BASE_URL = window.__TDMS_API_BASE_URL || 'http://127.0.0.1:8000/v1';

const defaultHeaders = {
  'Content-Type': 'application/json'
};

function buildUrl(path) {
  if (path.startsWith('http')) return path;
  return `${DEFAULT_BASE_URL}${path.startsWith('/') ? path : `/${path}`}`;
}

async function request(path, options = {}) {
  const response = await fetch(buildUrl(path), {
    headers: defaultHeaders,
    ...options
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || response.statusText);
  }
  if (response.status === 204) {
    return null;
  }
  const contentType = response.headers.get('content-type') || '';
  if (contentType.includes('application/json')) {
    return response.json();
  }
  return response.text();
}

export const api = {
  get: (path) => request(path),
  post: (path, body) => request(path, { method: 'POST', body: JSON.stringify(body) }),
  patch: (path, body) => request(path, { method: 'PATCH', body: JSON.stringify(body) }),
  delete: (path) => request(path, { method: 'DELETE' }),
  upload: async (path, file) => {
    const form = new FormData();
    form.append('file', file);
    const response = await fetch(buildUrl(path), {
      method: 'POST',
      body: form
    });
    if (!response.ok) {
      const text = await response.text();
      throw new Error(text || response.statusText);
    }
    return response.json();
  }
};

export { DEFAULT_BASE_URL as API_BASE_URL };


