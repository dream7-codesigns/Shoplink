/**
 * Daraja API Configuration
 * Contains all the credentials and URLs needed for M-PESA integration
 */

require('dotenv').config();

const sandboxBaseUrl = 'https://sandbox.safaricom.co.ke';
const productionBaseUrl = 'https://api.safaricom.co.ke';
const environment = process.env.DARAJA_ENVIRONMENT || 'sandbox';
const isProduction = environment === 'production';
const baseUrl = isProduction ? productionBaseUrl : sandboxBaseUrl;

module.exports = {
  // Daraja API Credentials - Loaded from environment variables
  consumerKey: process.env.DARAJA_CONSUMER_KEY,
  consumerSecret: process.env.DARAJA_CONSUMER_SECRET,
  
  // Business Details
  businessShortCode: process.env.DARAJA_BUSINESS_SHORTCODE || '174379',
  passkey: process.env.DARAJA_PASSKEY,
  
  // Environment (sandbox or production)
  environment,
  
  // Callback URL for receiving payment confirmations
  callbackUrl: process.env.DARAJA_CALLBACK_URL || 'https://your-domain.com/callback',
  
  // Daraja API URLs - Sandbox by default, production when DARAJA_ENVIRONMENT=production
  urls: {
    // OAuth endpoint for access token generation
    oauth: `${baseUrl}/oauth/v1/generate?grant_type=client_credentials`,
    
    // STK Push endpoint for initiating payments
    stkPush: `${baseUrl}/mpesa/stkpush/v1/processrequest`,
    
    // STK Push query endpoint for checking the result later
    stkQuery: `${baseUrl}/mpesa/stkpushquery/v1/query`
  },

  /**
   * Validate that the required configuration exists before hitting Safaricom APIs.
   */
  validateConfig() {
    const missing = [];

    if (!this.consumerKey) missing.push('DARAJA_CONSUMER_KEY');
    if (!this.consumerSecret) missing.push('DARAJA_CONSUMER_SECRET');
    if (!this.businessShortCode) missing.push('DARAJA_BUSINESS_SHORTCODE');
    if (!this.passkey) missing.push('DARAJA_PASSKEY');
    if (!this.callbackUrl) missing.push('DARAJA_CALLBACK_URL');

    return {
      valid: missing.length === 0,
      missing
    };
  }
};
