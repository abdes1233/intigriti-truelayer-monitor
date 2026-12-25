import os
import requests

INTIGRITI_TOKEN = os.environ["INTIGRITI_TOKEN"]
NTFY_TOPIC = os.environ["NTFY_TOPIC"]
NTFY_URL = "https://ntfy.sh"
PROGRAM_HANDLE = "truelayer"

def send_ntfy(title, message, priority=4, tags="white_check_mark,rocket"):
    url = f"{NTFY_URL}/{NTFY_TOPIC}"
    headers = {"Title": title, "Priority": str(priority), "Tags": tags}
    r = requests.post(url, data=message.encode("utf-8"), headers=headers, timeout=10)
    r.raise_for_status()
    print("ntfy notification sent.")

def main():
    url = "https://api.intigriti.com/external/researcher/v1/programs"
    headers = {"Authorization": f"Bearer {INTIGRITI_TOKEN}"}
    r = requests.get(url, headers=headers, timeout=15)
    r.raise_for_status()
    data = r.json()

    for program in data.get("records", []):
        if program.get("handle") == PROGRAM_HANDLE:
            status = program.get("status", {})
            status_id = status.get("id")
            status_value = status.get("value", "Unknown")
            print(f"Program: {PROGRAM_HANDLE} | Status: {status_value} (id={status_id})")
            if status_id == 3:
                send_ntfy(
                    "✅ Intigriti Program Open",
                    f"برنامج {PROGRAM_HANDLE} على Intigriti مفتوح الآن! روح ابعت تقريرك.",
                )
            return
    print("Program not found.")

if __name__ == "__main__":
    main()
