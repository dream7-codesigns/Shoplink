/**
 * Simple file-based payment store.
 * This keeps callback results between server restarts without requiring a database.
 */

const fs = require('fs');
const path = require('path');

class PaymentStore {
  constructor() {
    this.filePath = path.join(__dirname, '..', 'data', 'payments.json');
    this.ensureStoreExists();
  }

  ensureStoreExists() {
    const dirPath = path.dirname(this.filePath);

    if (!fs.existsSync(dirPath)) {
      fs.mkdirSync(dirPath, { recursive: true });
    }

    if (!fs.existsSync(this.filePath)) {
      fs.writeFileSync(this.filePath, '[]', 'utf8');
    }
  }

  readAll() {
    try {
      const raw = fs.readFileSync(this.filePath, 'utf8');
      const payments = JSON.parse(raw);
      return Array.isArray(payments) ? payments : [];
    } catch (error) {
      console.error('[PaymentStore] Failed to read payments:', error.message);
      return [];
    }
  }

  writeAll(payments) {
    fs.writeFileSync(this.filePath, JSON.stringify(payments, null, 2), 'utf8');
  }

  save(payment) {
    const payments = this.readAll();
    const existingIndex = payments.findIndex(
      (item) => item.checkoutRequestID === payment.checkoutRequestID
    );

    if (existingIndex >= 0) {
      payments[existingIndex] = {
        ...payments[existingIndex],
        ...payment
      };
    } else {
      payments.push(payment);
    }

    this.writeAll(payments);
    return payment;
  }

  findByCheckoutRequestID(checkoutRequestID) {
    return this.readAll().find(
      (payment) => payment.checkoutRequestID === checkoutRequestID
    );
  }
}

module.exports = new PaymentStore();
