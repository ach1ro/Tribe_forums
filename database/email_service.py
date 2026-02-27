import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()
MAIL_USERNAME = os.getenv("MAIL_USERNAME")
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")

# Настройки вашей почты
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

def send_verification_email(email_to: str, code: str):
    msg = MIMEMultipart()
    msg['From'] = MAIL_USERNAME
    msg['To'] = email_to
    msg['Subject'] = "Код подтверждения Tribe"

    body = f"Ваш код для завершения регистрации: {code}"
    msg.attach(MIMEText(body, 'plain'))

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls() # Шифрование
        server.login(MAIL_USERNAME, MAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Ошибка отправки почты: {e}")
        return False