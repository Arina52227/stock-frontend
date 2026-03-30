import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

EMAIL_HOST = os.getenv("EMAIL_HOST")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", 465))
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
EMAIL_FROM = os.getenv("EMAIL_FROM", EMAIL_USER)
EMAIL_FROM_NAME = os.getenv("EMAIL_FROM_NAME", "InvestApp")



def send_reset_code_email(to_email: str, code: str) -> dict:
    if not EMAIL_HOST or not EMAIL_USER or not EMAIL_PASSWORD:
        raise RuntimeError("EMAIL_HOST / EMAIL_USER / EMAIL_PASSWORD не заданы в .env")

    subject = "Восстановление пароля"
    html_body = f"""
    <html>
      <body>
        <h3>Код восстановления пароля</h3>
        <p>Ваш код: <b>{code}</b></p>
        <p>Срок действия: 5 минут.</p>
      </body>
    </html>
    """

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"{EMAIL_FROM_NAME} <{EMAIL_FROM}>"
    msg["To"] = to_email

    part = MIMEText(html_body, "html", "utf-8")
    msg.attach(part)

    server = smtplib.SMTP_SSL(EMAIL_HOST, EMAIL_PORT)
    try:
        server.login(EMAIL_USER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_FROM, [to_email], msg.as_string())
    finally:
        try:
            server.quit()
        except Exception:
            server.close()

    return {"status": "sent", "to": to_email}