// src/config.js
// Vercel sets import.meta.env.PROD to true automatically when deployed
const isProd = import.meta.env.PROD;

// When live, we use the Vercel /api proxy. Locally, we use your FastAPI port.
export const API_BASE_URL = isProd ? "/api" : "http://localhost:8000";
