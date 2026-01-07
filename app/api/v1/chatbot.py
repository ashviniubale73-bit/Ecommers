from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, Dict, Any
import re
import json
from app.db.session import get_db
from app import crud, schemas, models
from app.core.config import settings
import os

router = APIRouter()

class ChatMessage(BaseModel):
    message: str
    user_id: Optional[int] = None

class ChatResponse(BaseModel):
    response: str
    intent: str
    data: Optional[Dict[str, Any]] = None

class ChatBot:
    def __init__(self):
        # Check if OpenAI API key is available
        self.use_openai = bool(settings.OPENAI_API_KEY)
        
        if self.use_openai:
            try:
                import openai
                openai.api_key = settings.OPENAI_API_KEY
                self.openai_client = openai
            except ImportError:
                print("OpenAI library not installed. Using rule-based responses.")
                self.use_openai = False
        
        self.intents = {
            'greeting': {
                'patterns': [r'hello', r'hi', r'hey', r'greetings', r'sup'],
                'responses': [
                    "Hello! Welcome to our e-commerce store. How can I help you today?",
                    "Hi there! I'm here to assist you with any questions about our products or services.",
                    "Hey! What can I do for you today?"
                ]
            },
            'product_inquiry': {
                'patterns': [r'product', r'item', r'what do you have', r'available', r'catalog', r'products'],
                'responses': [
                    "We have a wide range of products. You can browse our categories like Electronics, Clothing, Home & Garden, etc.",
                    "We offer various products across multiple categories. What type of product are you looking for?"
                ]
            },
            'product_search': {
                'patterns': [r'find.*product', r'search.*product', r'looking for.*', r'need.*'],
                'responses': [
                    "I can help you find products. Could you specify what you're looking for?",
                    "Let me know what product you need, and I'll help you find it."
                ]
            },
            'order_status': {
                'patterns': [r'order', r'status', r'track', r'where.*order', r'delivery'],
                'responses': [
                    "To check your order status, you'll need to log in to your account and visit the order history page.",
                    "You can track your order status in your account dashboard once you're logged in."
                ]
            },
            'price_inquiry': {
                'patterns': [r'price', r'cost', r'how much', r'expensive', r'cheap'],
                'responses': [
                    "To get specific product prices, please browse our products page or search for a specific item.",
                    "Product prices are displayed on each product page. You can search for items to see their current prices."
                ]
            },
            'category_inquiry': {
                'patterns': [r'category', r'categories', r'types of.*', r'sections', r'departments'],
                'responses': [
                    "We have various categories including Electronics, Clothing, Home & Garden, Books, and more.",
                    "Our store is organized into several categories. You can browse Electronics, Clothing, Home & Kitchen, etc."
                ]
            },
            'goodbye': {
                'patterns': [r'bye', r'goodbye', r'quit', r'exit', r'thanks', r'thank you'],
                'responses': [
                    "Thank you for visiting our store! Feel free to come back if you have more questions.",
                    "Goodbye! We hope you found what you were looking for.",
                    "Thanks for chatting! Have a great day!"
                ]
            },
            'help': {
                'patterns': [r'help', r'support', r'assist', r'what can you do'],
                'responses': [
                    "I can help you find products, check order status, provide category information, and answer general questions about our store.",
                    "I'm here to assist with product searches, order inquiries, and store information. What do you need help with?"
                ]
            }
        }

    def classify_intent(self, message: str) -> str:
        message_lower = message.lower()
        
        for intent, data in self.intents.items():
            for pattern in data['patterns']:
                if re.search(pattern, message_lower):
                    return intent
        
        return 'unknown'

    def get_openai_response(self, message: str, db: Session, user_id: Optional[int] = None) -> str:
        """Generate response using OpenAI API if available"""
        try:
            # Get context about the e-commerce store
            categories = crud.get_categories(db, skip=0, limit=10)
            category_names = [cat.name for cat in categories]
            
            user_context = ""
            if user_id:
                user = crud.get_user(db, user_id)
                user_orders = crud.get_user_orders(db, user_id)
                user_context = f"The user is logged in as {user.email if user else 'unknown'}. They have {len(user_orders)} orders."
            
            prompt = f"""
            You are an e-commerce chatbot for a store that sells products in categories like: {', '.join(category_names[:5])}.
            {user_context}
            
            User message: {message}
            
            Provide a helpful response about the e-commerce store, products, orders, or other relevant information.
            """
            
            response = self.openai_client.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            print(f"Error with OpenAI API: {e}")
            return "I'm sorry, I'm having trouble connecting to our AI service. Let me help you with what I know."

    def generate_response(self, message: str, db: Session, user_id: Optional[int] = None) -> ChatResponse:
        intent = self.classify_intent(message)
        
        # If OpenAI is available and the message is complex, use OpenAI
        if self.use_openai and intent == 'unknown':
            response = self.get_openai_response(message, db, user_id)
        else:
            if intent == 'product_search':
                # Extract potential product name from the message
                words = message.lower().split()
                # Remove common words and keep potential product names
                potential_product = ' '.join([word for word in words if word not in ['i', 'am', 'looking', 'for', 'a', 'an', 'the', 'and', 'or', 'to', 'find']])
                
                if potential_product.strip():
                    # Search for products in the database
                    products = crud.get_products(db, skip=0, limit=5)  # Get first 5 products
                    product_names = [p.name for p in products if potential_product in p.name.lower()]
                    
                    if product_names:
                        response = f"I found these products matching your search: {', '.join(product_names[:3])}. You can browse more on our products page."
                    else:
                        response = f"I couldn't find products matching '{potential_product}'. Can you be more specific about what you're looking for?"
                else:
                    response = "I can help you find products. Could you specify what you're looking for?"
                    
            elif intent == 'order_status' and user_id:
                # If user is logged in, fetch their orders
                user_orders = crud.get_user_orders(db, user_id)
                if user_orders:
                    order_info = f"You have {len(user_orders)} order(s). The most recent is order #{user_orders[0].id} with status: {user_orders[0].status}."
                    response = order_info
                else:
                    response = "You don't have any orders yet. Start shopping to place your first order!"
            elif intent == 'order_status':
                response = "To check your order status, please log in to your account first."
            else:
                # Get a random response from the intent's responses
                import random
                responses = self.intents.get(intent, self.intents['unknown'])['responses']
                response = random.choice(responses)
        
        return ChatResponse(response=response, intent=intent)

# Initialize the chatbot
chatbot = ChatBot()

@router.post("/chat", response_model=ChatResponse)
def chat_with_bot(chat_message: ChatMessage, db: Session = Depends(get_db)):
    try:
        response = chatbot.generate_response(chat_message.message, db, chat_message.user_id)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")

@router.get("/chat/intents")
def get_chat_intents():
    """Return the list of recognized intents for debugging purposes"""
    return {"intents": list(chatbot.intents.keys())}