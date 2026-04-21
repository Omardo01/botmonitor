import telebot
import requests
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
COOLIFY_URL = os.getenv("COOLIFY_URL")
COOLIFY_TOKEN = os.getenv("COOLIFY_API_TOKEN")

print(f"🤖 Bot iniciando...")
print(f"🔗 Coolify URL: {COOLIFY_URL}")
print(f"🔑 Token configurado: {'Sí' if COOLIFY_TOKEN else 'NO'}")

bot = telebot.TeleBot(BOT_TOKEN)

HEADERS = {
    "Authorization": f"Bearer {COOLIFY_TOKEN}",
    "Content-Type": "application/json"
}

@bot.message_handler(commands=["status"])
def status(message):
    try:
        print(f"📡 Consultando {COOLIFY_URL}/api/v1/applications")
        r = requests.get(f"{COOLIFY_URL}/api/v1/applications", headers=HEADERS, timeout=10)
        print(f"✅ Respuesta: {r.status_code}")
        apps = r.json()
        if not apps:
            bot.reply_to(message, "No hay aplicaciones desplegadas.")
            return
        texto = "📊 *Estado de aplicaciones:*\n\n"
        for app in apps:
            nombre = app.get("name", "sin nombre")
            estado = app.get("status", "desconocido")
            emoji = "✅" if "running" in estado else "❌"
            texto += f"{emoji} *{nombre}*: {estado}\n"
        bot.reply_to(message, texto, parse_mode="Markdown")
    except Exception as e:
        print(f"❌ Error status: {e}")
        bot.reply_to(message, f"Error al consultar Coolify: {e}")

@bot.message_handler(commands=["recursos"])
def recursos(message):
    try:
        r = requests.get(f"{COOLIFY_URL}/api/v1/servers", headers=HEADERS, timeout=10)
        servers = r.json()
        if not servers:
            bot.reply_to(message, "No se encontraron servidores.")
            return
        texto = "🖥️ *Recursos del servidor:*\n\n"
        for server in servers:
            nombre = server.get("name", "sin nombre")
            cpu = server.get("cpu", "N/A")
            ram = server.get("ram", "N/A")
            texto += f"*{nombre}*\nCPU: {cpu}\nRAM: {ram}\n"
        bot.reply_to(message, texto, parse_mode="Markdown")
    except Exception as e:
        print(f"❌ Error recursos: {e}")
        bot.reply_to(message, f"Error al consultar recursos: {e}")

@bot.message_handler(commands=["logs"])
def logs(message):
    try:
        partes = message.text.split()
        if len(partes) < 2:
            bot.reply_to(message, "Uso: /logs <nombre_app>")
            return
        app_name = partes[1]
        r = requests.get(f"{COOLIFY_URL}/api/v1/applications", headers=HEADERS, timeout=10)
        apps = r.json()
        app = next((a for a in apps if a.get("name", "").lower() == app_name.lower()), None)
        if not app:
            bot.reply_to(message, f"App '{app_name}' no encontrada.")
            return
        app_uuid = app.get("uuid")
        r2 = requests.get(f"{COOLIFY_URL}/api/v1/applications/{app_uuid}/logs", headers=HEADERS, timeout=10)
        logs_data = r2.text[-3000:]
        bot.reply_to(message, f"📋 *Logs de {app_name}:*\n\n```{logs_data}```", parse_mode="Markdown")
    except Exception as e:
        print(f"❌ Error logs: {e}")
        bot.reply_to(message, f"Error al obtener logs: {e}")

print("✅ Bot listo, escuchando comandos...")
bot.infinity_polling()
