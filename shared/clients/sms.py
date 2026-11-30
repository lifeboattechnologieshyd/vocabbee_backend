from urllib.parse import quote
import requests

def send_otp_sms(mobile, otp):
    try:

        message = (
            f"Use OTP {otp} to login to VOCABBEE. "
            f"OTP is valid for 10 minutes. "
            f"Do not share this OTP with anyone."
        )

        url = (
            "https://full2ads.com/smsapi/index"
            f"?key=26911C63F0A654"
            f"&campaign=0"
            f"&routeid=1"
            f"&type=text"
            f"&contacts={mobile}"
            f"&senderid=VOCABE"
            f"&tlv=%7B%22DLT_ENTITY_ID%22%3A%221001548232379518414%22%2C%22DLT_TEMPLATE_ID%22%3A%221107178030754522073%22%7D"
            f"&msg={quote(message)}"
        )
        response = requests.get(
            url,
            timeout=10
        )
        print("SMS Response:", response.text)
        return True
    except Exception as e:
        print("SMS Error:", str(e))
        return False


def send_sms_to_mobile(var1, mobile, msg):
    try:
        print("\n========== LIFeboat OTP SMS STARTED ==========")
        print("Mobile:", mobile)
        print("Message ID:", msg)
        print("SMS Provider: Lifeboat Technologies")

        url = "https://sms.lifeboattechnologies.com/dev/bulkV2"

        params = {
            "authorization": "YOUR_AUTHORIZATION_TOKEN",
            "route": "dlt",
            "sender_id": "VOCABE",
            "message": msg,
            "variables_values": f"{var1}|",
            "flash": "0",
            "numbers": str(mobile)
        }

        print("Sending OTP SMS request...")

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        print("HTTP Status Code:", response.status_code)
        print("SMS Provider Response:", response.text)

        if response.status_code == 200:
            print("SUCCESS: SMS provider returned HTTP 200")
            print("========== LIFEBOAT OTP SMS COMPLETED ==========\n")
            return True

        print("FAILED: SMS provider returned an HTTP error")
        print("========== LIFEBOAT OTP SMS FAILED ==========\n")

        return False

    except Exception as e:
        print("OTP SMS Error:", str(e))
        print("========== LIFEBOAT OTP SMS EXCEPTION ==========\n")
        return False
