from fastapi import FastAPI, Request
import requests
import os

app = FastAPI()

# --- Configuración ---
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID        = os.getenv("CHAT_ID")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "mi_clave_secreta")

TELEGRAM_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"


def send_telegram(message: str):
    """Envía un mensaje a tu chat de Telegram."""
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    response = requests.post(TELEGRAM_URL, json=payload)
    return response.json()


@app.get("/")
def health_check():
    """Render necesita que el servidor responda en '/' para saber que está vivo."""
    return {"status": "ok", "message": "Bot activo 🤖"}


@app.post("/webhook")
async def webhook(request: Request):
    """
    TradingView enviará una petición POST aquí.
    El body puede ser texto plano o JSON, ambos funcionan.
    """
    # Verificar clave secreta (seguridad básica)
    secret = request.headers.get("X-Secret", "")
    if secret != WEBHOOK_SECRET:
        return {"error": "No autorizado"}, 401

    # Intentar leer como JSON primero, si no, como texto plano
    try:
        body = await request.json()
        # TradingView puede mandar campos como: ticker, close, volume, etc.
        ticker  = body.get("ticker", "N/A")
        price   = body.get("price", "N/A")
        signal  = body.get("signal", "N/A")
        message = body.get("message", "")

        if message:
            # Si TradingView mandó un mensaje personalizado, úsalo directo
            texto = f"📊 <b>Alerta TradingView</b>\n{message}"
        else:
            # Si mandó campos separados, arma el mensaje
            texto = (
                f"📊 <b>Alerta TradingView</b>\n"
                f"🪙 Ticker: <b>{ticker}</b>\n"
                f"💵 Precio: <b>{price}</b>\n"
                f"🚦 Señal: <b>{signal}</b>"
            )
    except Exception:
        # TradingView a veces manda texto plano
        raw = await request.body()
        texto = f"📊 <b>Alerta TradingView</b>\n{raw.decode('utf-8')}"

    send_telegram(texto)
    return {"status": "mensaje enviado"}

