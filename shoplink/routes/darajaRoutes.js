/**
 * Daraja Routes
 * Defines all the API endpoints for M-PESA payment operations
 */

const express = require('express');
const router = express.Router();
const darajaController = require('../controllers/darajaController');

/**
 * Route: GET /token
 * Purpose: Generate OAuth access token for Daraja API
 * Description: 
 *   This endpoint generates a new access token using Basic Auth (consumerKey:consumerSecret).
 *   The token is cached for efficiency and expires after ~1 hour.
 * Response: { success: true, access_token: string, expires_in: number }
 */
router.get('/token', (req, res) => {
  darajaController.generateToken(req, res);
});

/**
 * Route: POST /stkpush
 * Purpose: Initiate STK Push payment to customer's phone
 * Description:
 *   This sends a payment prompt (STK Push) to the customer's M-PESA registered phone.
 *   Customer will receive a popup to enter their M-PESA PIN.
 * Required Body Fields:
 *   - phoneNumber: Customer phone (format: 07XXXXXXXXX or 254XXXXXXXXX)
 *   - amount: Payment amount (whole number)
 *   - accountReference: (optional) Payment reference/description
 *   - transactionDesc: (optional) Transaction description
 * Response: { success: true, checkoutRequestID: string, customerMessage: string }
 */
router.post('/stkpush', (req, res) => {
  darajaController.stkPush(req, res);
});

/**
 * Route: POST /callback
 * Purpose: Receive payment confirmation from Safaricom
 * Description:
 *   This endpoint receives the callback from M-PESA when customer completes payment.
 *   It must be publicly accessible (use ngrok for local testing).
 *   Always returns ResultCode 0 to M-PESA to acknowledge receipt.
 * Request Body: M-PESA callback payload with payment results
 * Response: { ResultCode: 0, ResultDesc: string }
 */
router.post('/callback', (req, res) => {
  darajaController.handleCallback(req, res);
});

/**
 * Route: POST /status
 * Purpose: Check payment transaction status
 * Description:
 *   Query the status of a specific transaction by CheckoutRequestID.
 *   Useful for checking payment status if callback wasn't received.
 * Required Body Fields:
 *   - checkoutRequestID: The ID returned from /stkpush
 * Response: { success: true, transaction: object }
 */
router.post('/status', (req, res) => {
  darajaController.checkTransactionStatus(req, res);
});

/**
 * Route: GET /transactions
 * Purpose: List all transactions (for debugging/demo)
 * Description:
 *   Returns all stored transactions. In production, add authentication.
 * Response: { success: true, count: number, transactions: array }
 */
router.get('/transactions', (req, res) => {
  darajaController.getAllTransactions(req, res);
});

/**
 * Route: GET /health
 * Purpose: Health check endpoint
 * Description:
 *   Simple endpoint to verify the server is running.
 * Response: { status: 'OK', timestamp: string }
 */
router.get('/health', (req, res) => {
  res.json({
    status: 'OK',
    timestamp: new Date().toISOString(),
    service: 'Daraja M-PESA API'
  });
});

module.exports = router;
