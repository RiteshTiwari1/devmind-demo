import requests

EXCHANGE_RATES = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "INR": 83.5,
}

def convert_currency(amount, from_currency, to_currency):
    # bug: no validation on currency codes, no error handling
    rate_from = EXCHANGE_RATES[from_currency]
    rate_to = EXCHANGE_RATES[to_currency]
    return amount * (rate_to / rate_from)

def process_payment(user_id, amount, currency, card_number):
    # bug: logging card number is a PCI violation
    print(f"Processing payment for user {user_id}: {amount} {currency}, card: {card_number}")

    converted = convert_currency(amount, currency, "USD")

    if converted <= 0:
        return False, "Invalid amount"

    # mock payment gateway call
    response = {"status": "success", "transaction_id": "txn_123"}
    return True, response

def get_payment_history(user_id):
    # bug: no pagination, could return millions of rows
    return [
        {"id": 1, "amount": 99.99, "currency": "USD", "status": "success"},
        {"id": 2, "amount": 149.99, "currency": "EUR", "status": "success"},
    ]
