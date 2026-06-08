"""
Payment Processing Utilities for Shoplink
Handles payment transactions, callbacks, and integration with existing DSA
"""

import uuid
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from daraja_client import DarajaClient

logger = logging.getLogger(__name__)

class PaymentManager:
    """
    Payment processing manager that integrates with Shoplink's DSA infrastructure
    """
    
    def __init__(self, daraja_client: DarajaClient, data_store):
        """
        Initialize payment manager
        
        Args:
            daraja_client: Configured Daraja API client
            data_store: Shoplink data store instance
        """
        self.daraja_client = daraja_client
        self.data_store = data_store
        
        # Payment transaction tracking using existing HashTable
        self.transactions = data_store.transactions if hasattr(data_store, 'transactions') else None
        
        # Payment callback queue using existing Queue
        self.callback_queue = data_store.payment_callback_queue if hasattr(data_store, 'payment_callback_queue') else None
    
    def create_payment_transaction(self, order_id: str, phone_number: str, 
                                 amount: float, user_id: str) -> Dict:
        """
        Create a new payment transaction record
        
        Args:
            order_id: Unique order identifier
            phone_number: Customer M-Pesa number
            amount: Payment amount
            user_id: User ID
            
        Returns:
            Transaction record dictionary
        """
        transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        
        transaction = {
            'transaction_id': transaction_id,
            'order_id': order_id,
            'phone_number': phone_number,
            'amount': amount,
            'user_id': user_id,
            'payment_status': 'pending',
            'checkout_request_id': None,
            'mpesa_receipt': None,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'payment_attempts': 0,
            'max_attempts': 3,
            'next_retry_at': None,
            'callback_received': False
        }
        
        # Store transaction in HashTable
        if self.transactions:
            self.transactions.insert(transaction_id, transaction)
        
        return transaction
    
    def initiate_payment(self, order_id: str, phone_number: str, 
                        amount: float, user_id: str) -> Dict:
        """
        Initiate M-Pesa payment for an order
        
        Args:
            order_id: Order identifier
            phone_number: Customer M-Pesa number
            amount: Payment amount
            user_id: User ID
            
        Returns:
            Payment initiation response
        """
        # Validate phone number
        is_valid, formatted_phone = self.daraja_client.validate_phone_number(phone_number)
        if not is_valid:
            return {
                'success': False,
                'error': 'Invalid phone number format. Please use format: 254XXXXXXXXX or 07XXXXXXXXX'
            }
        
        # Create transaction record
        transaction = self.create_payment_transaction(order_id, formatted_phone, amount, user_id)
        
        # Initiate STK Push
        stk_response = self.daraja_client.initiate_stk_push(
            phone_number=formatted_phone,
            amount=amount,
            account_reference=order_id,
            transaction_desc=f"Shoplink Order {order_id}"
        )
        
        if stk_response['success']:
            # Update transaction with checkout request ID
            transaction['checkout_request_id'] = stk_response['checkout_request_id']
            transaction['payment_attempts'] = 1
            transaction['updated_at'] = datetime.now().isoformat()
            
            # Store updated transaction
            if self.transactions:
                self.transactions.insert(transaction['transaction_id'], transaction)

            self._attach_transaction_to_order(
                order_id,
                transaction['transaction_id'],
                stk_response['checkout_request_id'],
                formatted_phone
            )
            
            return {
                'success': True,
                'transaction_id': transaction['transaction_id'],
                'checkout_request_id': stk_response['checkout_request_id'],
                'customer_message': stk_response['customer_message'],
                'phone_number': formatted_phone
            }
        else:
            # Mark transaction as failed
            transaction['payment_status'] = 'failed'
            transaction['error_message'] = stk_response['error']
            transaction['updated_at'] = datetime.now().isoformat()
            
            if self.transactions:
                self.transactions.insert(transaction['transaction_id'], transaction)
            
            return {
                'success': False,
                'error': stk_response['error'],
                'transaction_id': transaction['transaction_id']
            }
    
    def check_payment_status(self, transaction_id: str) -> Dict:
        """
        Check the status of a payment transaction
        
        Args:
            transaction_id: Transaction identifier
            
        Returns:
            Payment status response
        """
        if not self.transactions:
            return {'success': False, 'error': 'Transaction storage not available'}
        
        # Get transaction record
        transaction = self.transactions.search(transaction_id)
        if not transaction:
            return {'success': False, 'error': 'Transaction not found'}
        
        if transaction['payment_status'] in ['completed', 'failed']:
            return {
                'success': True,
                'transaction_id': transaction_id,
                'payment_status': transaction['payment_status'],
                'mpesa_receipt': transaction.get('mpesa_receipt'),
                'final_amount': transaction.get('amount')
            }
        
        # Check with Daraja API
        if transaction['checkout_request_id']:
            status_response = self.daraja_client.check_transaction_status(
                transaction['checkout_request_id']
            )
            
            if status_response['success']:
                # Update transaction based on status
                if status_response.get('is_pending'):
                    transaction['payment_status'] = 'pending'
                elif status_response['transaction_successful']:
                    transaction['payment_status'] = 'completed'
                    transaction['mpesa_receipt'] = status_response.get('mpesa_receipt')
                    transaction['final_amount'] = status_response.get('amount') or transaction.get('amount')
                    transaction['confirmed_phone'] = status_response.get('phone_number') or transaction.get('phone_number')
                    transaction['completed_at'] = datetime.now().isoformat()
                    self._update_order_payment_status(transaction['order_id'], 'paid')
                else:
                    transaction['payment_status'] = 'failed'
                    transaction['error_message'] = status_response.get('result_description')
                    self._update_order_payment_status(transaction['order_id'], 'failed')
                
                transaction['updated_at'] = datetime.now().isoformat()
                
                # Store updated transaction
                self.transactions.insert(transaction_id, transaction)
                
                return {
                    'success': True,
                    'transaction_id': transaction_id,
                    'payment_status': transaction['payment_status'],
                    'mpesa_receipt': transaction.get('mpesa_receipt'),
                    'final_amount': transaction.get('final_amount') or transaction.get('amount'),
                    'result_description': status_response.get('result_description')
                }
            else:
                return {
                    'success': False,
                    'error': status_response['error'],
                    'transaction_id': transaction_id
                }
        
        return {
            'success': False,
            'error': 'No checkout request ID available',
            'transaction_id': transaction_id
        }
    
    def process_payment_callback(self, callback_data: Dict) -> Dict:
        """
        Process payment callback from Daraja
        
        Args:
            callback_data: Callback data from Daraja
            
        Returns:
            Processing result
        """
        try:
            # Extract callback information
            body = callback_data.get('Body', {})
            stk_callback = body.get('stkCallback', {})
            
            checkout_request_id = stk_callback.get('CheckoutRequestID')
            result_code = stk_callback.get('ResultCode')
            result_desc = stk_callback.get('ResultDesc')
            
            if not checkout_request_id:
                return {'success': False, 'error': 'Missing CheckoutRequestID'}
            
            # Find transaction by checkout request ID
            transaction_id = self._find_transaction_by_checkout_id(checkout_request_id)
            if not transaction_id:
                return {'success': False, 'error': 'Transaction not found for checkout ID'}
            
            # Get transaction
            transaction = self.transactions.search(transaction_id)
            if not transaction:
                return {'success': False, 'error': 'Transaction record not found'}
            
            # Update transaction based on callback
            if result_code == '0':  # Success
                transaction['payment_status'] = 'completed'
                
                # Extract M-Pesa receipt if available
                callback_metadata = stk_callback.get('CallbackMetadata', {})
                metadata_items = callback_metadata.get('Item', [])
                
                for item in metadata_items:
                    if item.get('Name') == 'MpesaReceiptNumber':
                        transaction['mpesa_receipt'] = item.get('Value')
                    elif item.get('Name') == 'Amount':
                        transaction['final_amount'] = item.get('Value')
                    elif item.get('Name') == 'PhoneNumber':
                        transaction['confirmed_phone'] = item.get('Value')
                
                transaction['completed_at'] = datetime.now().isoformat()
                
                # Update order status
                self._update_order_payment_status(transaction['order_id'], 'paid')
                
            else:  # Failed
                transaction['payment_status'] = 'failed'
                transaction['error_message'] = result_desc
                self._update_order_payment_status(transaction['order_id'], 'failed')
            
            transaction['callback_received'] = True
            transaction['updated_at'] = datetime.now().isoformat()
            
            # Store updated transaction
            self.transactions.insert(transaction_id, transaction)
            
            # Add to callback processing queue
            if self.callback_queue:
                self.callback_queue.enqueue({
                    'transaction_id': transaction_id,
                    'order_id': transaction['order_id'],
                    'status': transaction['payment_status'],
                    'processed_at': datetime.now().isoformat()
                })
            
            return {
                'success': True,
                'transaction_id': transaction_id,
                'order_id': transaction['order_id'],
                'payment_status': transaction['payment_status']
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Callback processing error: {str(e)}'
            }
    
    def _find_transaction_by_checkout_id(self, checkout_request_id: str) -> Optional[str]:
        """
        Find transaction ID by checkout request ID
        
        Args:
            checkout_request_id: Daraja checkout request ID
            
        Returns:
            Transaction ID or None if not found
        """
        if not self.transactions:
            return None
        
        # Search through all transactions
        for txn_id in self.transactions.keys():
            txn = self.transactions.search(txn_id)
            if txn and txn.get('checkout_request_id') == checkout_request_id:
                return txn_id
        
        return None
    
    def _update_order_payment_status(self, order_id: str, status: str) -> bool:
        """
        Update order payment status and trigger order processing if payment completed
        
        Args:
            order_id: Order identifier
            status: Payment status ('paid', 'failed', etc.)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            order = self.data_store.orders.search(order_id)
            if order:
                order['payment_status'] = status
                order['payment_updated_at'] = datetime.now().isoformat()
                
                # If payment is completed, update order status and trigger processing
                if status == 'paid':
                    if order.get('status') == 'processing':
                        self.data_store.orders.insert(order_id, order)
                        return True

                    order['status'] = 'processing'
                    order['payment_completed_at'] = datetime.now().isoformat()
                    
                    # Update trending and recommendations
                    for item in order.get('items', []):
                        product = self.data_store.products.search(item['product_id'])
                        if product:
                            for _ in range(item.get('quantity', 1)):
                                self.data_store.trending.record_purchase(item['product_id'])
                            self.data_store.recommendation_graph.record_purchase(
                                order.get('username'), item['product_id']
                            )
                    
                    # Add loyalty points
                    points_earned = int(order.get('total', 0))
                    self.data_store.vip_system.add_points(order.get('username'), points_earned)
                    
                    # Process order through queue
                    self.data_store.order_queue.add_order(order_id, 2)
                    self.data_store.order_queue.process_next()
                    
                    # Add delivery to queue
                    self.data_store.delivery_optimizer.add_delivery(order_id, 'city_center', 2)
                    
                    # Clear user's cart
                    if order.get('username') in self.data_store.cart_history:
                        self.data_store.cart_history[order.get('username')] = []
                elif status == 'failed':
                    order['status'] = 'payment_failed'
                
                self.data_store.orders.insert(order_id, order)
                return True
        except Exception as e:
            logger.exception("Error updating order payment status: %s", e)
        return False
    
    def get_transaction_history(self, user_id: str, limit: int = 50) -> List[Dict]:
        """
        Get payment transaction history for a user
        
        Args:
            user_id: User identifier
            limit: Maximum number of transactions to return
            
        Returns:
            List of transaction records
        """
        if not self.transactions:
            return []
        
        user_transactions = []
        for txn_id in self.transactions.keys():
            txn = self.transactions.search(txn_id)
            if txn and txn.get('user_id') == user_id:
                user_transactions.append(txn)
        
        # Sort by creation date (newest first)
        user_transactions.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        
        return user_transactions[:limit]
    
    def retry_failed_payment(self, transaction_id: str) -> Dict:
        """
        Retry a failed payment transaction
        
        Args:
            transaction_id: Transaction identifier
            
        Returns:
            Retry result
        """
        if not self.transactions:
            return {'success': False, 'error': 'Transaction storage not available'}
        
        transaction = self.transactions.search(transaction_id)
        if not transaction:
            return {'success': False, 'error': 'Transaction not found'}
        
        # Check if retry is allowed
        if transaction['payment_attempts'] >= transaction['max_attempts']:
            return {'success': False, 'error': 'Maximum retry attempts exceeded'}
        
        # Check if enough time has passed for retry (5 minutes)
        last_attempt = datetime.fromisoformat(transaction.get('updated_at', datetime.now().isoformat()))
        if datetime.now() - last_attempt < timedelta(minutes=5):
            return {'success': False, 'error': 'Please wait before retrying'}
        
        # Retry payment
        retry_response = self.daraja_client.initiate_stk_push(
            phone_number=transaction['phone_number'],
            amount=transaction['amount'],
            account_reference=transaction['order_id'],
            transaction_desc=f"Shoplink Order {transaction['order_id']} (Retry)"
        )
        
        if retry_response['success']:
            # Update transaction
            transaction['checkout_request_id'] = retry_response['checkout_request_id']
            transaction['payment_attempts'] += 1
            transaction['payment_status'] = 'pending'
            transaction['updated_at'] = datetime.now().isoformat()
            transaction['error_message'] = None
            
            self.transactions.insert(transaction_id, transaction)
            self._attach_transaction_to_order(
                transaction['order_id'],
                transaction_id,
                retry_response['checkout_request_id'],
                transaction['phone_number']
            )
            
            return {
                'success': True,
                'transaction_id': transaction_id,
                'checkout_request_id': retry_response['checkout_request_id'],
                'attempt': transaction['payment_attempts']
            }
        else:
            return {
                'success': False,
                'error': retry_response['error'],
                'transaction_id': transaction_id
            }

    def _attach_transaction_to_order(self, order_id: str, transaction_id: str,
                                     checkout_request_id: str, phone_number: str) -> None:
        order = self.data_store.orders.search(order_id)
        if not order:
            return

        order['transaction_id'] = transaction_id
        order['checkout_request_id'] = checkout_request_id
        order['phone_number'] = phone_number
        order['payment_status'] = 'pending'
        order['payment_updated_at'] = datetime.now().isoformat()
        self.data_store.orders.insert(order_id, order)
