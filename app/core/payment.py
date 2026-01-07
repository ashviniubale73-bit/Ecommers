import stripe
from app.core.config import settings

# Initialize Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY if hasattr(settings, 'STRIPE_SECRET_KEY') else None

def create_payment_intent(amount: int, currency: str = "usd"):
    """
    Create a Stripe PaymentIntent
    :param amount: Amount in cents
    :param currency: Currency code (default: usd)
    :return: PaymentIntent object
    """
    if not stripe.api_key:
        # Return a mock payment intent for development
        return {
            "id": "pi_mock",
            "client_secret": "mock_client_secret",
            "status": "requires_payment_method"
        }
    
    try:
        intent = stripe.PaymentIntent.create(
            amount=amount,
            currency=currency,
            automatic_payment_methods={
                "enabled": True,
            },
        )
        return intent
    except Exception as e:
        raise Exception(f"Error creating payment intent: {str(e)}")

def confirm_payment_intent(payment_intent_id: str):
    """
    Confirm a Stripe PaymentIntent
    :param payment_intent_id: The ID of the PaymentIntent to confirm
    :return: Confirmed PaymentIntent object
    """
    if not stripe.api_key or payment_intent_id == "pi_mock":
        # Return a mock confirmed payment intent for development
        return {
            "id": "pi_mock",
            "status": "succeeded"
        }
    
    try:
        intent = stripe.PaymentIntent.confirm(payment_intent_id)
        return intent
    except Exception as e:
        raise Exception(f"Error confirming payment intent: {str(e)}")