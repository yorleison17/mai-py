import time
import requests
import yfinance as yf
from flask import Flask
import threading

# ==============================
# CONFIGURACIÓN PRINCIPAL
# ==============================
TOKEN = "7581025511:AAEdxP8cPlynjkbfeXTDzKz_9JPjSb5MRN4"
CHAT_ID = "8264626126"
PAR = "XAUUSD=X"
URL_RENDER = "https://mai-py-6.onrender.com"

# ==============================
# FUNCIÓN PARA ENVIAR MENSAJE A TELEGRAM
# ==============================
def enviar_telegram(mensaje):
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        data = {"chat_id": CHAT_ID, "text": mensaje}
        requests.post(url, data=data)
    except Exception as e:
        print(f"Error al enviar mensaje: {e}")

# ==============================
# FUNCIÓN PRINCIPAL DE ALERTA
# ==============================
def verificar_precios():
    print("🚀 Bot iniciado, monitoreando XAU/USD cada 30 minutos...")
    enviar_telegram("✅ Bot de alertas XAU/USD iniciado correctamente (modo 24/7)")

    precio_anterior = None
    while True:
        try:
            datos = yf.download(PAR, period="1d", interval="30m", progress=False)
            if datos.empty:
                print("No se encontraron datos de precios para XAU/USD.")
                time.sleep(900)
                continue

            precio_actual = round(float(datos["Close"].iloc[-1]), 2)
            if precio_anterior is None:
                precio_anterior = precio_actual
                print(f"Precio inicial: {precio_actual}")
            else:
                cambio = ((precio_actual - precio_anterior) / precio_anterior) * 100
                if abs(cambio) >= 1.0:
                    direccion = "⬆️" if cambio > 0 else "⬇️"
                    mensaje = f"{direccion} Movimiento fuerte en XAU/USD\nCambio: {cambio:.2f}%\nPrecio actual: {precio_actual}"
                    enviar_telegram(mensaje)
                precio_anterior = precio_actual

            time.sleep(1800)  # Esperar 30 minutos
        except Exception as e:
            print(f"Error en verificación: {e}")
            time.sleep(900)

# ==============================
# FLASK PARA MANTENER VIVO EL SERVICIO EN RENDER
# ==============================
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot activo y funcionando 24/7 🚀"

def mantener_vivo():
    while True:
        try:
            requests.get(URL_RENDER)
            print("Manteniendo Render activo...")
        except:
            print("Error manteniendo vivo Render.")
        time.sleep(600)  # cada 10 minutos

# ==============================
# HILOS PARA EJECUCIÓN PARALELA
# ==============================
if __name__ == '__main__':
    threading.Thread(target=verificar_precios).start()
    threading.Thread(target=mantener_vivo).start()
    app.run(host='0.0.0.0', port=10000)
