import os
import requests

INTIGRITI_TOKEN = os.environ["INTIGRITI_TOKEN"]
NTFY_TOPIC = os.environ["NTFY_TOPIC"]
NTFY_URL = "https://ntfy.sh"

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

    programs = data.get("records", [])
    print(f"Total programs accessible: {len(programs)}")

    found = False
    for p in programs:
        name = p.get("name", "")
        handle = p.get("handle", "")
        program_id = p.get("id")  # هذا هو الـ UUID المطلوب
        status = p.get("status", {})
        status_id = status.get("id")
        status_value = status.get("value", "Unknown")

        # البحث عن أي برنامج يخص TrueLayer
        if "truelayer" in handle.lower() or "truelayer" in name.lower():
            found = True
            print(f"✅ Found TrueLayer program: {name} | handle: {handle} | id: {program_id}")
            print(f"   Status: {status_value} (id={status_id})")

            if status_id == 3:  # 3 = Open
                send_ntfy(
                    "✅ Intigriti Program Open",
                    f"برنامج {name} على Intigriti مفتوح الآن! روح ابعت تقريرك.",
                )

    if not found:
        print("⚠️ No TrueLayer program found in your accessible programs list.")
        print("👉 تأكد من أنك قمت بفتح صفحة البرنامج والضغط على Follow أو الانضمام إليه.")
        print("👉 إذا كان البرنامج خاصًا (Private/Invite-only)، فلن يظهر إلا بعد قبول دعوتك.")

if __name__ == "__main__":
    main()
