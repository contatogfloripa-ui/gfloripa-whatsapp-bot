import os
from flask import Flask, request, jsonify
import requests
import json

app = Flask(__name__)

# Configurações (Serão configuradas no Render depois)
ACCESS_TOKEN = os.environ.get("ACCESS_TOKEN")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID")
JETIMOB_KEY = os.environ.get("JETIMOB_KEY")
VERIFY_TOKEN = "GFloripa_Manus_2026"

@app.route("/webhook", methods=["GET"])
def verify():
    # Verificação do Webhook pela Meta
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if token == VERIFY_TOKEN:
        return challenge
    return "Token de verificação inválido", 403

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    
    # Lógica para processar mensagens recebidas
    if data.get("object") == "whatsapp_business_account":
        for entry in data.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                if "messages" in value:
                    for message in value.get("messages", []):
                        sender_id = message.get("from")
                        text = message.get("text", {}).get("body", "")
                        
                        # Aqui entra a inteligência do robô
                        responder_cliente(sender_id, text)
                        
                        # Envia para o Jetimob
                        enviar_jetimob(sender_id, text)
                        
    return jsonify({"status": "ok"}), 200

def responder_cliente(number, text):
    # Resposta automática inteligente
    url = f"https://graph.facebook.com/v25.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}", "Content-Type": "application/json"}
    
    # Mensagem de resposta (Pode ser personalizada com IA depois )
    resposta = "Olá! Recebi sua mensagem. Sou o assistente da GFloripa Imóveis. Como posso te ajudar com sua busca hoje?"
    
    payload = {
        "messaging_product": "whatsapp",
        "to": number,
        "type": "text",
        "text": {"body": resposta}
    }
    requests.post(url, headers=headers, json=payload)

def enviar_jetimob(number, text):
    # Integração com Jetimob
    url = "https://api.jetimob.com/v1/leads"
    headers = {"Authorization": f"Bearer {JETIMOB_KEY}", "Content-Type": "application/json"}
    payload = {
        "name": "Lead WhatsApp",
        "phone": number,
        "notes": f"Mensagem recebida: {text}",
        "source": "WhatsApp GFloripa"
    }
    requests.post(url, headers=headers, json=payload )

if __name__ == "__main__":
    app.run(port=5000)
