"""
Daraja API Client for M-Pesa Payment Integration
Handles OAuth authentication, STK Push, and transaction status queries
"""

import base64
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple

import requests

class DarajaClient:
    """
    Safaricom Daraja API wrapper for M-Pesa payments
    """
    
    def __init__(self, consumer_key: str, consumer_secret: str, 
                 business_shortcode: str, passkey: str, 
                 callback_url: str, environment: str = "sandbox"):
        """
        Initialize Daraja client
        
        Args:
            consumer_key: Daraja API consumer key
            consumer_secret: Daraja API consumer secret
            business_shortcode: Business shortcode (6 digits)
            passkey: Security passkey for STK Push
            callback_url: URL for payment callbacks
            environment: "sandbox" or "production"
        """
        self.consumer_key = consumer_key
        self.consumer_secret = consumer_secret
        self.business_shortcode = business_shortcode
        self.passkey = passkey
        self.callback_url = callback_url
        self.environment = environment
        
        # API endpoints
        if environment == "sandbox":
            self.base_url = "https://sandbox.safaricom.co.ke"
            self.oauth_url = f"{self.base_url}/oauth/v1/generate?grant_type=client_credentials"
            self.stk_push_url = f"{self.base_url}/mpesa/stkpush/v1/processrequest"
            self.status_url = f"{self.base_url}/mpesa/stkpushquery/v1/query"
        else:
            self.base_url = "https://api.safaricom.co.ke"
            self.oauth_url = f"{self.base_url}/oauth/v1/generate?grant_type=client_credentials"
            self.stk_push_url = f"{self.base_url}/mpesa/stkpush/v1/processrequest"
            self.status_url = f"{self.base_url}/mpesa/stkpushquery/v1/query"
        
        self.access_token = None
        self.token_expires_at = None
    
    def _get_access_token(self) -> Optional[str]:
        """
        Get OAuth access token from Daraja API
        
        Returns:
            Access token string or None if failed
        """
        # Check if existing token is still valid
        if self.access_token and self.token_expires_at:
            if datetime.now() < self.token_expires_at:
                return self.access_token
        
        try:
            # Create basic auth header
            auth_string = f"{self.consumer_key}:{self.consumer_secret}"
            auth_bytes = auth_string.encode('ascii')
            auth_b64 = base64.b64encode(auth_bytes)
            
            headers = {
                'Authorization': f'Basic {auth_b64.decode("ascii")}'
            }
            
            response = requests.get(self.oauth_url, headers=headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            self.access_token = data['access_token']
            
            # Token expires in 1 hour; refresh a little early to avoid expiry mid-request.
            expires_in = int(data.get('expires_in', 3600))
            self.token_expires_at = datetime.now() + timedelta(seconds=max(expires_in - 300, 60))
            
            return self.access_token
            
        except requests.exceptions.RequestException as e:
            print(f"Error getting access token: {e}")
            return None
        except KeyError as e:
            print(f"Error parsing access token response: {e}")
            return None
    
    def _generate_password(self, timestamp: str) -> str:
        """
        Generate password for STK Push API
        
        Returns:
            Base64 encoded password string
        """
        password_str = f"{self.business_shortcode}{self.passkey}{timestamp}"
        password_bytes = password_str.encode('ascii')
        password_b64 = base64.b64encode(password_bytes)
        return password_b64.decode("ascii")
    
    def initiate_stk_push(self, phone_number: str, amount: float, 
                         account_reference: str, transaction_desc: str) -> Dict:
        """
        Initiate M-Pesa STK Push payment
        
        Args:
            phone_number: Customer phone number (format: 254XXXXXXXXX)
            amount: Amount to charge
            account_reference: Order ID or reference
            transaction_desc: Transaction description
            
        Returns:
            Dictionary with response data or error
        """
        access_token = self._get_access_token()
        if not access_token:
            return {
                'success': False,
                'error': 'Failed to obtain access token'
            }
        
        try:
            # Format phone number (ensure it starts with 254)
            if not phone_number.startswith('254'):
                if phone_number.startswith('0'):
                    phone_number = '254' + phone_number[1:]
                elif phone_number.startswith('+'):
                    phone_number = phone_number[1:]
                else:
                    phone_number = '254' + phone_number
            
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            password = self._generate_password(timestamp)
            
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'BusinessShortCode': self.business_shortcode,
                'Password': password,
                'Timestamp': timestamp,
                'TransactionType': 'CustomerPayBillOnline',
                'Amount': int(amount),
                'PartyA': phone_number,
                'PartyB': self.business_shortcode,
                'PhoneNumber': phone_number,
                'CallBackURL': self.callback_url,
                'AccountReference': account_reference,
                'TransactionDesc': transaction_desc
            }
            
            response = requests.post(self.stk_push_url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('ResponseCode') == '0':
                return {
                    'success': True,
                    'checkout_request_id': data.get('CheckoutRequestID'),
                    'merchant_request_id': data.get('MerchantRequestID'),
                    'response_description': data.get('ResponseDescription'),
                    'customer_message': data.get('CustomerMessage')
                }
            else:
                return {
                    'success': False,
                    'error': data.get('ResponseDescription', 'Unknown error'),
                    'error_code': data.get('ResponseCode')
                }
                
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': f'Network error: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Unexpected error: {str(e)}'
            }
    
    def check_transaction_status(self, checkout_request_id: str) -> Dict:
        """
        Check the status of an STK Push transaction
        
        Args:
            checkout_request_id: Checkout request ID from initiate_stk_push
            
        Returns:
            Dictionary with transaction status or error
        """
        access_token = self._get_access_token()
        if not access_token:
            return {
                'success': False,
                'error': 'Failed to obtain access token'
            }
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            password = self._generate_password(timestamp)
            
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'BusinessShortCode': self.business_shortcode,
                'Password': password,
                'Timestamp': timestamp,
                'CheckoutRequestID': checkout_request_id
            }
            
            response = requests.post(self.status_url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('ResponseCode') == '0':
                # Extract transaction details
                result_code = data.get('ResultCode')
                result_desc = data.get('ResultDesc')
                
                if result_code is None:
                    return {
                        'success': True,
                        'transaction_successful': False,
                        'is_pending': True,
                        'result_code': None,
                        'result_description': result_desc or 'Transaction status is still pending',
                        'mpesa_receipt': None,
                        'amount': None,
                        'phone_number': None
                    }

                # Check if transaction was successful
                is_successful = str(result_code) == '0'
                
                # Extract M-Pesa receipt if available
                mpesa_receipt = None
                metadata = (
                    data.get('CallbackMetadata', {}).get('Item', [])
                    or data.get('ResultParameters', {}).get('ResultParameter', [])
                    or data.get('Metadata', [])
                )
                for item in metadata:
                    if item.get('Name') == 'MpesaReceiptNumber':
                        mpesa_receipt = item.get('Value')
                        break
                
                return {
                    'success': True,
                    'transaction_successful': is_successful,
                    'result_code': result_code,
                    'result_description': result_desc,
                    'mpesa_receipt': mpesa_receipt,
                    'amount': _extract_metadata_value(metadata, 'Amount'),
                    'phone_number': _extract_metadata_value(metadata, 'PhoneNumber') or _extract_metadata_value(metadata, 'ReceiverParty')
                }
            else:
                return {
                    'success': False,
                    'error': data.get('ResponseDescription', 'Unknown error'),
                    'error_code': data.get('ResponseCode')
                }
                
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'error': f'Network error: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Unexpected error: {str(e)}'
            }
    
    def validate_phone_number(self, phone_number: str) -> Tuple[bool, str]:
        """
        Validate and format Kenyan phone number
        
        Args:
            phone_number: Phone number to validate
            
        Returns:
            Tuple of (is_valid, formatted_number)
        """
        # Remove any non-digit characters
        clean_number = ''.join(filter(str.isdigit, phone_number))
        
        # Check if it's a valid Kenyan number
        if len(clean_number) == 12 and clean_number.startswith('254'):
            return True, clean_number
        elif len(clean_number) == 10 and clean_number.startswith('0'):
            return True, '254' + clean_number[1:]
        elif len(clean_number) == 9 and clean_number.startswith('7'):
            return True, '254' + clean_number
        else:
            return False, phone_number


def _extract_metadata_value(items, name: str):
    for item in items:
        if item.get('Name') == name:
            return item.get('Value')
    return None
