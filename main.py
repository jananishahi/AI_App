from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import os
import stripe
from fastapi.responses import JSONResponse
import base64
import requests
from gtts import gTTS
import uuid
from moviepy import ImageClip, AudioFileClip

# -------------------------------
# Setup
# -------------------------------
app = FastAPI()

# Mount static files
app.mount("/", StaticFiles(directory=".", html=True), name="static")
app.mount("/output", StaticFiles(directory="output"), name="output")

# Stripe setup
stripe.api_key = "sk_test_your_secret_key_here"  # Replace with your Stripe secret key

# PayPal setup
PAYPAL_CLIENT_ID = "AXOweshcZIPbPcnc5ClMziTSvGyMCY6iRjnL7R93poAM3_2sPBPyAZYUGhB2ZcSznxKkOASzQCbFLNzK"
PAYPAL_SECRET = "••••••••••••••••"  # Replace with actual secret
PAYPAL_API = "https://api.sandbox.paypal.com"  # Use sandbox for testing

os.makedirs("output", exist_ok=True)

def get_paypal_token():
    auth = base64.b64encode(f"{PAYPAL_CLIENT_ID}:{PAYPAL_SECRET}".encode()).decode()
    headers = {"Authorization": f"Basic {auth}"}
    data = {"grant_type": "client_credentials"}
    response = requests.post(f"{PAYPAL_API}/v1/oauth2/token", headers=headers, data=data)
    return response.json()["access_token"]

@app.post("/create-payment-intent")
async def create_payment_intent():
    try:
        # Create a PaymentIntent with amount and currency
        payment_intent = stripe.PaymentIntent.create(
            amount=1000,  # Amount in cents (e.g., $10.00)
            currency="usd",
            automatic_payment_methods={"enabled": True},
        )
        return JSONResponse(content={"client_secret": payment_intent.client_secret})
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=400)

@app.post("/create-paypal-order")
def create_paypal_order(amount: str = "5.00", currency: str = "USD"):
    token = get_paypal_token()
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    data = {
        "intent": "CAPTURE",
        "purchase_units": [{"amount": {"currency_code": currency, "value": amount}}]
    }
    response = requests.post(f"{PAYPAL_API}/v2/checkout/orders", headers=headers, json=data)
    return response.json()

@app.post("/capture-paypal-order")
def capture_paypal_order(order_id: str):
    token = get_paypal_token()
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    response = requests.post(f"{PAYPAL_API}/v2/checkout/orders/{order_id}/capture", headers=headers)
    return response.json()

@app.post("/generate-video")
def generate_video(data: dict):
    text = data.get("text", "")
    if not text:
        return JSONResponse(content={"error": "Text is required"}, status_code=400)

    # Generate audio
    tts = gTTS(text)
    audio_file = f"temp_audio_{uuid.uuid4()}.mp3"
    tts.save(audio_file)

    # Create image
    from PIL import Image
    img = Image.new('RGB', (640, 480), color='black')
    image_file = f"temp_image_{uuid.uuid4()}.png"
    img.save(image_file)

    # Get audio duration
    audio_clip = AudioFileClip(audio_file)
    duration = audio_clip.duration

    # Create video
    image_clip = ImageClip(image_file, duration=duration)
    video = image_clip.set_audio(audio_clip)
    video_file = f"output/{uuid.uuid4()}.mp4"
    video.write_videofile(video_file, fps=24)

    # Clean up
    os.remove(audio_file)
    os.remove(image_file)

    return JSONResponse(content={"video_url": f"/output/{os.path.basename(video_file)}"})
