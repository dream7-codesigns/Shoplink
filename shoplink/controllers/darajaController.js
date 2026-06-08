/**
 * Daraja Controller
 * Handles token generation, STK Push requests, callbacks, and payment status lookups.
 */

const axios = require('axios');
const config = require('../config/darajaConfig');
const DarajaUtils = require('../utils/darajaUtils');
const paymentStore = require('../services/paymentStore');

class DarajaController {
  constructor() {
    this.accessToken = null;
    this.tokenExpiry = null;
    this.isProduction = (process.env.NODE_ENV || 'development') === 'production';
  }

  async generateToken(req, res) {
    const tokenResponse = await this.getAccessToken();

    if (!tokenResponse.success) {
      return res.status(500).json(tokenResponse);
    }

    return res.json(tokenResponse);
  }

  async stkPush(req, res) {
    try {
      const { phoneNumber, amount, accountReference, transactionDesc } = req.body;

      if (!phoneNumber || amount === undefined) {
        return res.status(400).json({
          success: false,
          error: 'phoneNumber and amount are required'
        });
      }

      const formattedPhone = DarajaUtils.formatPhoneNumber(String(phoneNumber));
      if (!formattedPhone) {
        return res.status(400).json({
          success: false,
          error: 'Invalid phone number. Use 07XXXXXXXX, 7XXXXXXXX, or 254XXXXXXXXX.'
        });
      }

      const numericAmount = Number(amount);
      if (!Number.isFinite(numericAmount) || numericAmount <= 0) {
        return res.status(400).json({
          success: false,
          error: 'amount must be a positive number'
        });
      }

      const tokenResponse = await this.getAccessToken();
      if (!tokenResponse.success) {
        return res.status(500).json(tokenResponse);
      }

      const timestamp = DarajaUtils.generateTimestamp();

      // Daraja password format: Base64(BusinessShortCode + Passkey + Timestamp)
      const password = DarajaUtils.generatePassword(
        config.businessShortCode,
        config.passkey,
        timestamp
      );

      const payload = {
        BusinessShortCode: config.businessShortCode,
        Password: password,
        Timestamp: timestamp,
        TransactionType: 'CustomerPayBillOnline',
        Amount: Math.round(numericAmount),
        PartyA: formattedPhone,
        PartyB: config.businessShortCode,
        PhoneNumber: formattedPhone,
        CallBackURL: config.callbackUrl,
        AccountReference: accountReference || 'Shoplink',
        TransactionDesc: transactionDesc || 'Shoplink payment'
      };

      const response = await axios.post(config.urls.stkPush, payload, {
        headers: {
          Authorization: `Bearer ${tokenResponse.access_token}`,
          'Content-Type': 'application/json'
        },
        timeout: 30000
      });

      const result = response.data;

      // Safaricom accepts the request when ResponseCode === "0".
      if (result.ResponseCode !== '0') {
        return res.status(400).json({
          success: false,
          error: result.ResponseDescription || 'STK push request was rejected',
          data: result
        });
      }

      paymentStore.save({
        checkoutRequestID: result.CheckoutRequestID,
        merchantRequestID: result.MerchantRequestID,
        phoneNumber: formattedPhone,
        amount: Math.round(numericAmount),
        accountReference: payload.AccountReference,
        transactionDesc: payload.TransactionDesc,
        status: 'pending',
        responseCode: result.ResponseCode,
        responseDescription: result.ResponseDescription,
        customerMessage: result.CustomerMessage,
        timestamp,
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
      });

      return res.json({
        success: true,
        message: 'STK push initiated successfully',
        data: result
      });
    } catch (error) {
      console.error('[STK Push] Error:', error.response?.data || error.message);

      return res.status(500).json({
        success: false,
        error: 'Failed to initiate STK push',
        details: error.response?.data || error.message
      });
    }
  }

  async handleCallback(req, res) {
    try {
      if (!this.isProduction) {
        console.log('[Callback] Received callback:', JSON.stringify(req.body, null, 2));
      }

      const stkCallback = req.body?.Body?.stkCallback;
      if (!stkCallback) {
        return res.status(400).json({
          ResultCode: 1,
          ResultDesc: 'Invalid callback payload'
        });
      }

      const metadataItems = stkCallback.CallbackMetadata?.Item || [];
      const metadata = {};

      for (const item of metadataItems) {
        metadata[item.Name] = item.Value;
      }

      const existing = paymentStore.findByCheckoutRequestID(stkCallback.CheckoutRequestID) || {};
      const isSuccess = Number(stkCallback.ResultCode) === 0;

      paymentStore.save({
        ...existing,
        checkoutRequestID: stkCallback.CheckoutRequestID,
        merchantRequestID: stkCallback.MerchantRequestID,
        status: isSuccess ? 'success' : 'failed',
        resultCode: stkCallback.ResultCode,
        resultDesc: stkCallback.ResultDesc,
        mpesaReceiptNumber: metadata.MpesaReceiptNumber || null,
        transactionDate: metadata.TransactionDate || null,
        amount: metadata.Amount ?? existing.amount ?? null,
        phoneNumber: metadata.PhoneNumber ? String(metadata.PhoneNumber) : existing.phoneNumber,
        callbackMetadata: metadata,
        callbackPayload: req.body,
        updatedAt: new Date().toISOString()
      });

      return res.status(200).json({
        ResultCode: 0,
        ResultDesc: 'Callback processed successfully'
      });
    } catch (error) {
      console.error('[Callback] Error:', error.message);

      // Safaricom retries when it does not receive an acknowledgment.
      return res.status(200).json({
        ResultCode: 0,
        ResultDesc: 'Callback received'
      });
    }
  }

  async checkTransactionStatus(req, res) {
    try {
      const { checkoutRequestID } = req.body;

      if (!checkoutRequestID) {
        return res.status(400).json({
          success: false,
          error: 'checkoutRequestID is required'
        });
      }

      const localPayment = paymentStore.findByCheckoutRequestID(checkoutRequestID);
      if (localPayment) {
        return res.json({
          success: true,
          source: 'local-store',
          transaction: localPayment
        });
      }

      const tokenResponse = await this.getAccessToken();
      if (!tokenResponse.success) {
        return res.status(500).json(tokenResponse);
      }

      const timestamp = DarajaUtils.generateTimestamp();
      const password = DarajaUtils.generatePassword(
        config.businessShortCode,
        config.passkey,
        timestamp
      );

      const response = await axios.post(
        config.urls.stkQuery,
        {
          BusinessShortCode: config.businessShortCode,
          Password: password,
          Timestamp: timestamp,
          CheckoutRequestID: checkoutRequestID
        },
        {
          headers: {
            Authorization: `Bearer ${tokenResponse.access_token}`,
            'Content-Type': 'application/json'
          },
          timeout: 30000
        }
      );

      return res.json({
        success: true,
        source: 'daraja-api',
        transaction: response.data
      });
    } catch (error) {
      console.error('[Status] Error:', error.response?.data || error.message);

      return res.status(500).json({
        success: false,
        error: 'Failed to check transaction status',
        details: error.response?.data || error.message
      });
    }
  }

  getAllTransactions(req, res) {
    if (this.isProduction) {
      return res.status(403).json({
        success: false,
        error: 'Transaction listing is disabled in production'
      });
    }

    const transactions = paymentStore.readAll();

    return res.json({
      success: true,
      count: transactions.length,
      transactions
    });
  }

  async getAccessToken() {
    const validation = config.validateConfig();
    if (!validation.valid) {
      return {
        success: false,
        error: `Missing environment variables: ${validation.missing.join(', ')}`
      };
    }

    if (this.accessToken && this.tokenExpiry && new Date() < this.tokenExpiry) {
      return {
        success: true,
        access_token: this.accessToken,
        expires_in: Math.floor((this.tokenExpiry.getTime() - Date.now()) / 1000),
        cached: true
      };
    }

    try {
      const auth = DarajaUtils.generateBasicAuth(
        config.consumerKey,
        config.consumerSecret
      );

      const response = await axios.get(config.urls.oauth, {
        headers: {
          Authorization: `Basic ${auth}`
        },
        timeout: 30000
      });

      this.accessToken = response.data.access_token;
      const expiresIn = Number(response.data.expires_in || 0);
      this.tokenExpiry = new Date(Date.now() + Math.max(expiresIn - 60, 0) * 1000);

      return {
        success: true,
        access_token: this.accessToken,
        expires_in: expiresIn,
        cached: false
      };
    } catch (error) {
      console.error('[Token] Error:', error.response?.data || error.message);

      return {
        success: false,
        error: 'Failed to generate access token',
        details: error.response?.data || error.message
      };
    }
  }
}

module.exports = new DarajaController();
