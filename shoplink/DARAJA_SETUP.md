# Daraja M-Pesa Payment Integration Setup

This guide explains how to set up and configure the Daraja M-Pesa payment integration in Shoplink.

## Overview

Shoplink now supports real M-Pesa payments through Safaricom's Daraja API. Customers can pay for orders using their M-Pesa accounts during checkout.

## Features

- **STK Push**: Initiates M-Pesa payment prompts directly to customer phones
- **Real-time Status Checking**: Automatically verifies payment completion
- **Callback Handling**: Receives instant payment confirmations from Daraja
- **Retry Mechanism**: Allows retry of failed payments
- **Transaction History**: Complete payment transaction tracking
- **DSA Integration**: Uses existing HashTable, Queue, and Stack implementations

## Setup Instructions

### 1. Get Daraja API Credentials

1. Visit [Daraja Developer Portal](https://developer.safaricom.co.ke/)
2. Create an account or sign in
3. Create a new app to get Consumer Key and Consumer Secret
4. For testing, use the sandbox environment with these credentials:
   - Consumer Key: Available in your Daraja dashboard
   - Consumer Secret: Available in your Daraja dashboard
   - Business Shortcode: 174379 (sandbox)
   - Passkey: Available in your Daraja dashboard

### 2. Configure Environment Variables

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Update `.env` with your actual credentials:
   ```env
   DARAJA_CONSUMER_KEY=your_consumer_key
   DARAJA_CONSUMER_SECRET=your_consumer_secret
   DARAJA_BUSINESS_SHORTCODE=174379
   DARAJA_PASSKEY=your_passkey
   DARAJA_ENVIRONMENT=sandbox
   ```

### 3. Set Up Callback URL

#### For Local Development:

1. Install ngrok for exposing localhost:
   ```bash
   npm install -g ngrok
   ```

2. Start ngrok:
   ```bash
   ngrok http 5000
   ```

3. Copy the ngrok URL (e.g., `https://abc123.ngrok.io`)

4. Update your `.env`:
   ```env
   DARAJA_CALLBACK_URL=https://abc123.ngrok.io/api/payment/callback
   ```

#### For Production:

1. Deploy your application to a server with HTTPS
2. If you are using the included Render setup, deploy both services from the root `render.yaml`
3. Update the callback URL in `.env`:
   ```env
   DARAJA_CALLBACK_URL=https://your-domain.com/api/payment/callback
   ```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Application

```bash
python app.py
```

## Payment Flow

1. **Customer Checkout**: Customer adds items to cart and proceeds to checkout
2. **Phone Entry**: Customer enters their M-Pesa phone number
3. **STK Push**: System initiates M-Pesa payment prompt
4. **Customer Confirmation**: Customer enters M-Pesa PIN on their phone
5. **Payment Processing**: System verifies payment completion
6. **Order Processing**: Order is processed after successful payment

## API Endpoints

### Payment APIs

- `POST /api/checkout` - Create order and initiate payment
- `POST /api/payment/initiate` - Initiate payment for existing order
- `POST /api/payment/status` - Check payment transaction status
- `POST /api/payment/callback` - Daraja callback endpoint (no auth required)
- `POST /api/payment/retry` - Retry failed payment
- `GET /api/payment/transactions` - Get user transaction history

## Error Handling

The system handles various error scenarios:

- **Invalid Phone Numbers**: Validates phone format before payment
- **Network Issues**: Automatic retry mechanism for failed requests
- **Payment Timeouts**: Status checking for up to 10 minutes
- **Insufficient Funds**: Clear error messages to customers
- **API Rate Limits**: Proper error handling for API limits

## Security Considerations

- **Credential Storage**: Store Daraja credentials in environment variables
- **Callback Validation**: Verify callback authenticity
- **Request Validation**: Validate all payment requests
- **Amount Verification**: Ensure payment amounts match order totals
- **Transaction Integrity**: Prevent duplicate transactions

## Testing

### Sandbox Testing

Use the sandbox environment for testing:

1. Use sandbox credentials from Daraja dashboard
2. Test with phone number: 254708374149 (Daraja test number)
3. Use M-Pesa PIN: 000000 (for sandbox)

### Test Scenarios

1. **Successful Payment**: Complete checkout with valid details
2. **Failed Payment**: Test with insufficient funds scenarios
3. **Timeout**: Test payment timeout handling
4. **Invalid Phone**: Test phone number validation
5. **Network Issues**: Test with poor connectivity

## Troubleshooting

### Common Issues

1. **"Failed to obtain access token"**
   - Check Consumer Key and Secret
   - Verify network connectivity
   - Ensure correct API endpoints

2. **"Invalid phone number format"**
   - Use format: 07XXXXXXXXX or 254XXXXXXXXX
   - Ensure 9-12 digits total

3. **"Callback not received"**
   - Check ngrok is running (for local testing)
   - Verify callback URL is accessible
   - Check firewall settings

4. **"Payment timeout"**
   - Customer didn't complete M-Pesa prompt
   - Network issues with M-Pesa
   - Incorrect phone number

### Debug Mode

Enable debug logging by setting:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Production Deployment

1. **Use Production Credentials**: Switch from sandbox to production
2. **HTTPS Required**: Ensure your domain has SSL certificate
3. **If Using Render**: Point `DARAJA_CALLBACK_URL` to your public Flask service, not the private payment service
4. **Public Callback URL**: Use `https://your-domain.com/api/payment/callback`
5. **Monitor Callbacks**: Set up monitoring for callback failures
6. **Database Persistence**: Consider persistent storage for transactions
5. **Load Balancing**: Handle high traffic during flash sales

## Support

For Daraja API issues:
- [Daraja Documentation](https://developer.safaricom.co.ke/docs)
- [Daraja Support](https://developer.safaricom.co.ke/support)

For Shoplink integration issues:
- Check application logs
- Verify environment variables
- Test with sandbox first
