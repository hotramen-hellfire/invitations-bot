from flask import Flask, request, jsonify
import requests
import os
from dotenv import load_dotenv
from generate import generate_card_bytes

load_dotenv()

app = Flask(__name__)

ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "mysecret12345")

@app.route('/webhook', methods=['GET', 'POST'])
def webhook():
    if request.method == 'GET':
        if request.args.get('hub.verify_token') == VERIFY_TOKEN:
            return request.args.get('hub.challenge'), 200
        return 'Invalid verify token', 403

    # Handle incoming messages
    try:
        data = request.get_json()
        entry = data['entry'][0]['changes'][0]['value']
        
        if 'messages' in entry:
            msg = entry['messages'][0]
            from_number = msg['from']
            
            if msg['type'] == 'text':
                name = msg['text']['body'].strip()
                
                if len(name) < 2:
                    send_text(from_number, "❌ Please send a proper name (at least 2 characters).")
                    return jsonify({"status": "ok"}), 200
                
                # Generate invitation card
                img_io, filename = generate_card_bytes(name)
                
                # Send confirmation text
                # send_text(from_number, f"✅ Your invitation card for:\n*{name}*")
                # Send the image
                send_image(from_number, img_io, filename, name)
                
                
    except Exception as e:
        print("Error:", e)

    return jsonify({"status": "ok"}), 200


def send_text(to: str, text: str):
    url = f"https://graph.facebook.com/v22.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text}
    }
    requests.post(url, headers=headers, json=payload)

def send_image(to: str, img_io, filename: str, name: str):
    # Step 1: Upload the image to Meta to get a Media ID
    upload_url = f"https://graph.facebook.com/v22.0/{PHONE_NUMBER_ID}/media"
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}
    img_io.seek(0)
    
    files = {
        'file': (filename, img_io, 'image/png'),
        'type': (None, 'image/png'),
        'messaging_product': (None, 'whatsapp'),
    }
    
    upload_res = requests.post(upload_url, headers=headers, files=files)
    media_id = upload_res.json().get('id')
    
    if not media_id:
        print("❌ Failed to upload media:", upload_res.json())
        return

    # Step 2: Send the message using the Media ID
    send_url = f"https://graph.facebook.com/v22.0/{PHONE_NUMBER_ID}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "image",
        "image": {"id": media_id, "caption": f"Your Invitation Card for {name}."}
    }
    
    res = requests.post(send_url, headers=headers, json=payload)
    print("✅ Send attempt response:", res.json())


if __name__ == '__main__':
    print("✅ WhatsApp Invitation Bot is running...")
    print(f"Test Number: +1 555 183 9921")
    app.run(port=5000, debug=True)
