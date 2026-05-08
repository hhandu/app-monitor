import time
import smtplib
import os

from ctypes import Structure, windll, c_uint, sizeof, byref
from dotenv import load_dotenv
from email.mime.text import MIMEText
from datetime import datetime

# LOAD ENV
load_dotenv()

# SETTINGS
IDLE_LIMIT = 60   # 1 minute

GMAIL_USER = os.getenv("GMAIL_USER")
GMAIL_PASS = os.getenv("GMAIL_PASS")
RECEIVER   = os.getenv("RECEIVER")


# WINDOWS IDLE DETECTION
class LASTINPUTINFO(Structure):
    _fields_ = [
        ('cbSize', c_uint),
        ('dwTime', c_uint),
    ]


def get_idle_seconds():
    lastInputInfo = LASTINPUTINFO()
    lastInputInfo.cbSize = sizeof(lastInputInfo)

    windll.user32.GetLastInputInfo(byref(lastInputInfo))

    millis = windll.kernel32.GetTickCount() - lastInputInfo.dwTime

    return millis / 1000.0


# SEND EMAIL
def send_email(subject, body):

    try:
        msg = MIMEText(body)

        msg["Subject"] = subject
        msg["From"] = GMAIL_USER
        msg["To"] = RECEIVER

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(GMAIL_USER, GMAIL_PASS)

            smtp.sendmail(
                GMAIL_USER,
                RECEIVER,
                msg.as_string()
            )

        print(f"Email sent: {subject}")

    except Exception as e:
        print("Email error:", e)


# FORMAT TIME
def format_duration(seconds):

    minutes = int(seconds // 60)
    seconds = int(seconds % 60)

    return f"{minutes}m {seconds}s"


# START
print("User Activity Monitor Started")
print("-" * 40)

idle_alert_sent = False

try:

    while True:

        idle_seconds = get_idle_seconds()

        print(f"Idle: {int(idle_seconds)} seconds", end="\r")

        # SEND ALERT
        if idle_seconds >= IDLE_LIMIT and not idle_alert_sent:

            idle_time = format_duration(idle_seconds)

            send_email(
                subject="User Inactive Alert",
                body=(
                    f"No keyboard or mouse activity detected.\n\n"
                    f"Idle time: {idle_time}\n"
                    f"Time: {datetime.now().strftime('%d %B %Y %H:%M:%S')}"
                )
            )

            print(f"\nInactive for {idle_time}")

            idle_alert_sent = True

        # RESET WHEN USER RETURNS
        if idle_seconds < 5:
            idle_alert_sent = False

        time.sleep(5)

except KeyboardInterrupt:

    print("\nMonitoring stopped.")