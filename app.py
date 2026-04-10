import os
import json
import requests
from flask import Flask, request

app = Flask(__name__)

# Configurações (Servidor definidas no Render depois)
TOKEN_DE_ACESSO = os.environ.get("ACCESS_TOKEN")
ID_DO_NUMERO_DE_TELEFONE = os.environ.get("PHONE_NUMBER_ID")
JETIMOB_KEY = os.environ.get("JETIMOB_KEY", "")
VERIFICAR_TOKEN = "GFloripa_Manus_2026"

# Rota raiz para teste
@app.route("/", methods=["GET"])
def home():
    """Rota raiz para verificar se o servidor está online"""
    return json.dumps({"status": "online", "message": "GFloripa WhatsApp Bot está funcionando!"}), 200

# Rota GET para verificação do webhook pela Meta
@app.route("/webhook", methods=["GET"])
def verificar():
    """Verifica o webhook pela Meta"""
    token = request.args.get("hub.verify_token")
    desafio = request.args.get("hub.challenge")
    
    if token == VERIFICAR_TOKEN:
        return desafio
    else:
        return json.dumps({"status": "erro", "message": "Token de verificação inválido"}), 403

# Rota POST para receber mensagens do WhatsApp
@app.route("/webhook", methods=["POST"])
def webhook():
    """Recebe mensagens do WhatsApp e responde automaticamente"""
    dados = request.get_json()
    
    # Verifica se há mensagens no payload
    if dados.get("object") == "whatsapp_business_account":
        try:
            # Extrai informações da mensagem
            for entrada in dados.get("entry", []):
                for mudanca in entrada.get("changes", []):
                    valor = mudanca.get("value", {})
                    
                    # Processa mensagens recebidas
                    for mensagem in valor.get("messages", []):
                        numero_remetente = mensagem.get("from")
                        id_mensagem = mensagem.get("id")
                        tipo_mensagem = mensagem.get("type", "text")
                        
                        # Extrai o texto da mensagem
                        if tipo_mensagem == "text":
                            texto_mensagem = mensagem.get("text", {}).get("body", "")
                        else:
                            texto_mensagem = f"[{tipo_mensagem}]"
                        
                        # Processa a mensagem
                        responder_cliente(numero_remetente, texto_mensagem)
                        
                        # Envia para Jetimob se configurado
                        if JETIMOB_KEY:
                            enviar_jetimob(numero_remetente, texto_mensagem)
            
            # Retorna 200 OK para a Meta
            return json.dumps({"status": "ok"}), 200
        
        except Exception as erro:
            print(f"Erro ao processar mensagem: {erro}")
            return json.dumps({"status": "erro", "message": str(erro)}), 500
    
    return json.dumps({"status": "ok"}), 200

def responder_cliente(numero_remetente, texto_mensagem):
    """Envia uma resposta automática para o cliente"""
    try:
        # URL da API do WhatsApp
        url = f"https://graph.facebook.com/v25.0/{ID_DO_NUMERO_DE_TELEFONE}/messages"
        
        # Cabeçalhos da requisição
        cabecalhos = {
            "Authorization": f"Bearer {TOKEN_DE_ACESSO}",
            "Content-Type": "application/json"
        }
        
        # Lógica de resposta inteligente
        resposta = gerar_resposta(texto_mensagem )
        
        # Payload da mensagem
        carga_util = {
            "messaging_product": "whatsapp",
            "to": numero_remetente,
            "type": "text",
            "text": {
                "body": resposta
            }
        }
        
        # Envia a mensagem
        resposta_api = requests.post(url, json=carga_util, headers=cabecalhos, timeout=10)
        
        if resposta_api.status_code != 200:
            print(f"Erro ao enviar mensagem: {resposta_api.text}")
    
    except Exception as erro:
        print(f"Erro ao responder cliente: {erro}")

def gerar_resposta(texto_mensagem):
    """Gera uma resposta inteligente baseada na mensagem recebida"""
    texto_lower = texto_mensagem.lower()
    
    # Respostas predefinidas
    if any(palavra in texto_lower for palavra in ["oi", "olá", "opa", "e aí"]):
        return "Olá! 👋 Bem-vindo à GFloripa Imóveis! Como posso ajudá-lo hoje? 🏠"
    
    elif any(palavra in texto_lower for palavra in ["imóvel", "casa", "apartamento", "aluguel", "comprar", "vender"]):
        return "Ótimo! Estou aqui para ajudá-lo a encontrar o imóvel perfeito em Florianópolis! 🏡\n\nQual tipo de imóvel você procura? (casa, apartamento, terreno, etc.)"
    
    elif any(palavra in texto_lower for palavra in ["preço", "valor", "quanto custa", "orçamento"]):
        return "Para informações sobre preços e valores, por favor deixe seus dados e um de nossos consultores entrará em contato! 💰"
    
    elif any(palavra in texto_lower for palavra in ["localização", "onde", "bairro", "região"]):
        return "Florianópolis é uma cidade incrível! 🌴 Temos imóveis em vários bairros. Qual região você prefere?"
    
    elif any(palavra in texto_lower for palavra in ["obrigado", "valeu", "thanks", "obg"]):
        return "De nada! Fico feliz em ajudar! Se precisar de mais informações, é só chamar! 😊"
    
    else:
        return f"Recebi sua mensagem: \"{texto_mensagem}\"\n\nComo posso ajudá-lo com imóveis em Florianópolis? 🏠"

def enviar_jetimob(numero_remetente, texto_mensagem):
    """Envia os dados do lead para o Jetimob"""
    try:
        url = "https://api.jetimob.com/v1/leads"
        
        cabecalhos = {
            "Authorization": f"Bearer {JETIMOB_KEY}",
            "Content-Type": "application/json"
        }
        
        carga_util = {
            "nome": f"Lead WhatsApp {numero_remetente}",
            "telefone": numero_remetente,
            "notas": f"Mensagem: {texto_mensagem}",
            "fonte": "WhatsApp Bot GFloripa"
        }
        
        resposta = requests.post(url, json=carga_util, headers=cabecalhos, timeout=10 )
        
        if resposta.status_code != 200:
            print(f"Erro ao enviar para Jetimob: {resposta.text}")
    
    except Exception as erro:
        print(f"Erro ao enviar para Jetimob: {erro}")

# Rota para health check
@app.route("/health", methods=["GET"])
def health():
    """Verifica a saúde do servidor"""
    return json.dumps({"status": "healthy", "service": "gfloripa-bot"}), 200

if __name__ == "__main__":
    # Inicia o servidor Flask
    app.run(host="0.0.0.0", port=10000, debug=False)
