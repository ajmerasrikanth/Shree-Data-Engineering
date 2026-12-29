
def get_payment_scenario(order_number):

    if 1 <= order_number <= 30000:
        return "successful_first_attempt"

    elif 30000 < order_number <= 37500:
        return "failed_then_successful"

    elif 37500 < order_number <= 42500:
        return "partial_payments"

    elif 42500 < order_number <= 47500:
        return "failed_only"

    elif 47500 < order_number <= 50000:
        return "pending"

    else:
        raise ValueError(
            f"Invalid order number: {order_number}"
        )
