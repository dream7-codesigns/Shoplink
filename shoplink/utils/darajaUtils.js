/**
 * Utility functions for Daraja API integration
 * Handles password encoding, timestamp generation, and phone formatting
 */

class DarajaUtils {
  /**
   * Generate timestamp in YYYYMMDDHHMMSS format (Kenyan time)
   * This timestamp is used in the STK Push password
   * @returns {string} Timestamp in YYYYMMDDHHMMSS format
   */
  static generateTimestamp() {
    const parts = new Intl.DateTimeFormat('en-GB', {
      timeZone: 'Africa/Nairobi',
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hourCycle: 'h23'
    }).formatToParts(new Date());

    const values = Object.fromEntries(
      parts
        .filter((part) => part.type !== 'literal')
        .map((part) => [part.type, part.value])
    );

    return `${values.year}${values.month}${values.day}${values.hour}${values.minute}${values.second}`;
  }

  /**
   * Generate STK Push password
   * Format: Base64(BusinessShortcode + Passkey + Timestamp)
   * This password is required for STK Push API authentication
   * @param {string} shortCode - Business shortcode (6 digits)
   * @param {string} passkey - Daraja passkey
   * @param {string} timestamp - Timestamp in YYYYMMDDHHMMSS format
   * @returns {string} Base64 encoded password
   */
  static generatePassword(shortCode, passkey, timestamp) {
    // Concatenate: BusinessShortcode + Passkey + Timestamp
    const passwordString = `${shortCode}${passkey}${timestamp}`;
    
    // Encode to Base64
    return Buffer.from(passwordString).toString('base64');
  }

  /**
   * Format phone number to international format (254XXXXXXXXX)
   * M-PESA requires phone numbers in this specific format
   * @param {string} phone - Phone number in various formats
   * @returns {string} Formatted phone number or null if invalid
   */
  static formatPhoneNumber(phone) {
    if (!phone) {
      return null;
    }

    // Remove any non-digit characters
    const cleanPhone = phone.replace(/\D/g, '');
    
    // Check if it's already in international format (254XXXXXXXXX)
    if (cleanPhone.length === 12 && cleanPhone.startsWith('254')) {
      return cleanPhone;
    }
    
    // Check if it starts with 07XXXXXXXX (Kenyan format)
    if (cleanPhone.length === 10 && cleanPhone.startsWith('07')) {
      return `254${cleanPhone.substring(1)}`;
    }
    
    // Check if it starts with 7XXXXXXXX (without leading 0)
    if (cleanPhone.length === 9 && cleanPhone.startsWith('7')) {
      return `254${cleanPhone}`;
    }
    
    // Invalid format
    return null;
  }

  /**
   * Validate phone number format
   * @param {string} phone - Phone number to validate
   * @returns {boolean} True if valid, false otherwise
   */
  static isValidPhoneNumber(phone) {
    const formatted = this.formatPhoneNumber(phone);
    return formatted !== null;
  }

  /**
   * Generate Basic Auth header for OAuth
   * Format: Base64(ConsumerKey:ConsumerSecret)
   * @param {string} consumerKey - Daraja consumer key
   * @param {string} consumerSecret - Daraja consumer secret
   * @returns {string} Base64 encoded auth string
   */
  static generateBasicAuth(consumerKey, consumerSecret) {
    const authString = `${consumerKey}:${consumerSecret}`;
    return Buffer.from(authString).toString('base64');
  }
}

module.exports = DarajaUtils;
