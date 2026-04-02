import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

EMAIL_HOST = os.getenv("EMAIL_HOST")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", 465))
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
EMAIL_FROM_NAME = os.getenv("EMAIL_FROM_NAME", "InvestTicker")



# Письмо восстановления пароля
def send_reset_code_email(to_email: str, code: str) -> dict:
    if not EMAIL_HOST or not EMAIL_USER or not EMAIL_PASSWORD:
        raise RuntimeError("EMAIL настройки не заданы")

    subject = "Восстановление пароля"

    html_body = f"""
    <html>
      <body>
        <h2>Восстановление пароля</h2>
        <p>Ваш код для сброса пароля:</p>
        <h1>{code}</h1>
        <p>Код действителен в течение 5 минут.</p>
      </body>
    </html>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"{EMAIL_FROM_NAME} <{EMAIL_USER}>"
    msg["To"] = to_email

    msg.attach(MIMEText(html_body, "html", "utf-8"))

    server = smtplib.SMTP_SSL(EMAIL_HOST, EMAIL_PORT)
    try:
        server.login(EMAIL_USER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_USER, [to_email], msg.as_string())
    finally:
        server.quit()

    return {"status": "sent"}