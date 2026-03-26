import os
import re
from dotenv import load_dotenv
import requests

load_dotenv()

SMSC_LOGIN = os.getenv("SMSC_LOGIN")
SMSC_PASSWORD = os.getenv("SMSC_PASSWORD")
SMSC_SENDER = os.getenv("SMSC_SENDER", "InvestApp")

SMSC_URL = "https://smsc.ru/sys/send.php"


def normalize_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone)

    # 8XXXXXXXXXX -> 7XXXXXXXXXX
    if len(digits) == 11 and digits.startswith("8"):
        digits = "7" + digits[1:]

    return digits


def send_sms_code(phone: str, code: str) -> str:
    if not SMSC_LOGIN or not SMSC_PASSWORD:
        raise RuntimeError("Не заданы SMSC_LOGIN / SMSC_PASSWORD в .env")

    normalized_phone = normalize_phone(phone)
    message = f"code : {code}"

    params = {
        "login": SMSC_LOGIN,
        "psw": SMSC_PASSWORD,
        "phones": normalized_phone,
        "mes": message,
        #"charset": "utf-8",
        "fmt": 3,
    }

    # sender опционален
   # if SMSC_SENDER:
        #params["sender"] = SMSC_SENDER

    response = requests.post(SMSC_URL, data=params, timeout=30)
    response.raise_for_status()

    data = response.json()

    # При fmt=3 SMSC отдаёт JSON
    if "error" in data:
        raise RuntimeError(f"SMSC error: {data['error']}")

    return str(data)