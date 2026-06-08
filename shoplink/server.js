/**
 * Shoplink Daraja Payment Server
 * Main Express server for handling M-PESA payments via Daraja API
 */

const express = require('express');
const cors = require('cors');
require('dotenv').config();

// Import routes
const darajaRoutes = require('./routes/darajaRoutes');

// Initialize Express app
const app = express();
const PORT = process.env.PORT || 5000;
const NODE_ENV = process.env.NODE_ENV || 'development';
const ALLOWED_ORIGIN = process.env.CORS_ORIGIN || '*';

// ============================================
// MIDDLEWARE SETUP
// ============================================

// Enable CORS for frontend communication
// Allow requests from any origin (restrict in production)
app.use(cors({
  origin: ALLOWED_ORIGIN,
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
  allowedHeaders: ['Content-Type', 'Authorization']
}));

// Parse JSON request bodies
app.use(express.json());

// Parse URL-encoded request bodies
app.use(express.urlencoded({ extended: true }));

if (NODE_ENV !== 'production') {
  app.use((req, res, next) => {
    console.log(`[${new Date().toISOString()}] ${req.method} ${req.path}`);
    next();
  });
}

// ============================================
// ROUTES SETUP
// ============================================

// Expose the same payment routes in two places:
// 1. /token, /stkpush, /callback for the exact endpoints requested
// 2. /api/payment/* for a namespaced API version
app.use('/', darajaRoutes);
app.use('/api/payment', darajaRoutes);

// Root endpoint
app.get('/', (req, res) => {
  res.json({
    message: 'Shoplink Daraja Payment API Server',
    status: 'running',
    endpoints: {
      token: 'GET /token or /api/payment/token',
      stkPush: 'POST /stkpush or /api/payment/stkpush',
      callback: 'POST /callback or /api/payment/callback',
      status: 'POST /status or /api/payment/status',
      transactions: 'GET /transactions or /api/payment/transactions',
      health: 'GET /health or /api/payment/health'
    },
    documentation: 'See README.md for usage instructions'
  });
});

// API info endpoint
app.get('/api', (req, res) => {
  res.json({
    name: 'Shoplink Payment API',
    version: '1.0.0',
    environment: process.env.DARAJA_ENVIRONMENT || 'sandbox',
    baseUrl: `/api/payment`
  });
});

// ============================================
// ERROR HANDLING
// ============================================

// 404 handler - Route not found
app.use((req, res) => {
  res.status(404).json({
    success: false,
    error: 'Route not found',
    availableRoutes: [
      '/token',
      '/stkpush',
      '/callback',
      '/status',
      '/transactions',
      '/health',
      '/api/payment/token',
      '/api/payment/stkpush',
      '/api/payment/callback',
      '/api/payment/status',
      '/api/payment/transactions',
      '/api/payment/health'
    ]
  });
});

// Global error handler
app.use((err, req, res, next) => {
  console.error('[Error]', err.message);
  
  res.status(500).json({
    success: false,
    error: 'Internal server error',
    message: err.message
  });
});

// ============================================
// SERVER STARTUP
// ============================================

app.listen(PORT, () => {
  console.log('=================================');
  console.log('  Shoplink Daraja Payment Server');
  console.log('=================================');
  console.log(`  Server running on port ${PORT}`);
  console.log(`  Environment: ${process.env.DARAJA_ENVIRONMENT || 'sandbox'}`);
  console.log(`  Node environment: ${NODE_ENV}`);
  console.log('');
  console.log('  Available Endpoints:');
  console.log(`  - Token:      http://localhost:${PORT}/token`);
  console.log(`  - STK Push:   http://localhost:${PORT}/stkpush`);
  console.log(`  - Callback:   http://localhost:${PORT}/callback`);
  console.log(`  - Status:     http://localhost:${PORT}/status`);
  console.log(`  - Health:     http://localhost:${PORT}/health`);
  console.log('');
  console.log('  For local testing with ngrok:');
  console.log('  1. Install ngrok: npm install -g ngrok');
  console.log(`  2. Run: ngrok http ${PORT}`);
  console.log('  3. Copy the ngrok URL to DARAJA_CALLBACK_URL');
  console.log('=================================');
});

module.exports = app;
