import stripe
from app.core.config import settings
from app.db import models
from sqlalchemy.orm import Session
from fastapi import HTTPException

# Initialize Stripe
if settings.STRIPE_API_KEY:
    stripe.api_key = settings.STRIPE_API_KEY

class PaymentService:
    
    @staticmethod
    def create_checkout_session(user_id: int, user_email: str):
        if not settings.STRIPE_API_KEY:
             # For dev without keys, simulate success link immediately or raise error?
             # Let's raise error to be clear, or return a mock URL if mock data is ON.
             if settings.USE_MOCK_DATA:
                 return f"{settings.DOMAIN_NAME}/dashboard?payment_success=true&mock=true"
             raise ValueError("Stripe API Key is missing")

        try:
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[
                    {
                        'price_data': {
                            'currency': 'usd',
                            'unit_amount': 2000, # $20.00
                            'product_data': {
                                'name': '50 RightsKeeper Credits',
                                'description': 'credits to scan 50 videos',
                            },
                        },
                        'quantity': 1,
                    },
                ],
                mode='payment',
                success_url=settings.DOMAIN_NAME + '/dashboard?payment_success=true',
                cancel_url=settings.DOMAIN_NAME + '/dashboard?payment_cancelled=true',
                client_reference_id=str(user_id), # Store user ID to redeem credits later
                metadata={
                    "user_id": user_id,
                    "email": user_email
                }
            )
            return checkout_session.url
        except Exception as e:
            print(f"Stripe Error: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    @staticmethod
    def handle_webhook(payload: bytes, sig_header: str, db: Session):
        if not settings.STRIPE_WEBHOOK_SECRET:
             raise ValueError("Webhook secret not set")

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
        except ValueError as e:
            # Invalid payload
            raise HTTPException(status_code=400, detail="Invalid payload")
        except stripe.error.SignatureVerificationError as e:
            # Invalid signature
            raise HTTPException(status_code=400, detail="Invalid signature")

        # Handle the event
        if event['type'] == 'checkout.session.completed':
            session = event['data']['object']
            PaymentService._fulfill_order(session, db)

        return {"status": "success"}

    @staticmethod
    def _fulfill_order(session, db: Session):
        user_id = session.get('client_reference_id')
        if not user_id:
             print("No user_id in session")
             return

        # Find User
        user = db.query(models.User).filter(models.User.id == int(user_id)).first()
        if user:
            # Add 50 Credits
            user.credits += 50
            db.commit()
            print(f"Added 50 credits to user {user.email}")
        else:
            print(f"User ID {user_id} not found during fullfilment")
