import requests
from bs4 import BeautifulSoup
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import time
import re

# --- CONFIGURACIÓN DEL USUARIO ---
URL = "https://ais.usvisa-info.com/es-co/niv/schedule/XXXXXX/appointment"  # Reemplaza XXXXXX por tu número real
EMAIL_ORIGEN = "botvisa2025@gmail.com"
CLAVE_APP = "lmls fsjy lyyd gsum"
EMAIL_DESTINO = "pedroruizasesor@gmail.com"

# --- CONFIGURACIÓN DE TIEMPO ---
INTERVALO_REVISION = 3 * 60       # Cada 3 minutos
INTERVALO_RECORDATORIO = 60 * 60  # Cada 1 hora
FECHA_LIMITE = datetime(2026, 10, 6)  # Solo fechas ANTES de esta

ultima_alerta = None

# --- FUNCIÓN PARA ENVIAR CORREO ---
def enviar_correo(asunto, mensaje):
    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_ORIGEN
        msg["To"] = EMAIL_DESTINO
        msg["Subject"] = asunto
        msg.attach(MIMEText(mensaje, "plain"))

        servidor = smtplib.SMTP("smtp.gmail.com", 587)
        servidor.starttls()
        servidor.login(EMAIL_ORIGEN, CLAVE_APP)
        servidor.send_message(msg)
        servidor.quit()
        print("✅ Correo enviado correctamente.")
    except Exception as e:
        print(f"⚠️ Error al enviar correo: {e}")

# --- FUNCIÓN PRINCIPAL DE REVISIÓN ---
def revisar_citas():
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        respuesta = requests.get(URL, headers=headers)
        if respuesta.status_code != 200:
            print(f"⚠️ Error al revisar la página: {respuesta.status_code}")
            return None

        sopa = BeautifulSoup(respuesta.text, "html.parser")
        texto = sopa.get_text().lower()

        # Buscar todas las fechas tipo "10 octubre 2025" o "5 jul 2026"
        fechas = re.findall(r"(\d{1,2}\s+(?:ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic)[a-z]*\s+\d{4})", texto)

        fechas_validas = []
        for f in fechas:
            try:
                fecha = datetime.strptime(f, "%d %b %Y")
            except ValueError:
                try:
                    fecha = datetime.strptime(f, "%d %B %Y")
                except:
                    continue
            if fecha < FECHA_LIMITE:
                fechas_validas.append(fecha.strftime("%d %B %Y"))

        if fechas_validas:
            return fechas_validas
        elif "no hay citas disponibles" in texto:
            return []
        else:
            return []
    except Exception as e:
        print(f"⚠️ Error al revisar la página: {e}")
        return None

# --- INICIO DEL BOT ---
print("🔍 Bot iniciado. Revisando cada 3 minutos...")

enviar_correo(
    "📬 Bot de citas iniciado",
    "El bot ha comenzado a revisar citas cada 3 minutos.\n\nSe enviará un recordatorio cada hora si no se detectan citas disponibles."
)
ultima_alerta = datetime.now()

# --- BUCLE PRINCIPAL ---
while True:
    ahora = datetime.now()
    fechas = revisar_citas()

    if fechas is None:
        print(f"⚠️ {ahora.strftime('%H:%M:%S')} - Error al revisar.")
    elif len(fechas) > 0:
        asunto = "🎉 ¡Citas disponibles antes del 6 de octubre!"
        mensaje = f"Se detectaron citas en las siguientes fechas:\n\n" + "\n".join(fechas) + f"\n\n👉 Verifica tu cuenta: {URL}"
        enviar_correo(asunto, mensaje)
        ultima_alerta = ahora
    else:
        print(f"⏳ {ahora.strftime('%H:%M:%S')} - Sin fechas antes del 6 de octubre.")
        if (ahora - ultima_alerta) >= timedelta(seconds=INTERVALO_RECORDATORIO):
            enviar_correo(
                "⏰ Recordatorio: sin citas aún",
                f"Hasta las {ahora.strftime('%H:%M:%S')} no se han encontrado citas antes del 6 de octubre.\n\nEl bot sigue revisando cada 3 minutos."
            )
            ultima_alerta = ahora

    time.sleep(INTERVALO_REVISION)
