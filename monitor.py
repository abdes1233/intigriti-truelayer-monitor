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
    # نطلب جميع الحالات (Open, Suspended, Closing) بدون تصفية statusId
    url = "https://api.intigriti.com/external/researcher/v1/programs?limit=500"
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
        status = p.get("status", {})
        status_id = status.get("id")
        status_value = status.get("value", "Unknown")

        if "truelayer" in handle.lower() or "truelayer" in name.lower():
            found = True
            print(f"✅ Found TrueLayer program: {name} | handle: {handle} | status: {status_value} (id={status_id})")

            if status_id == 3:  # Open
                send_ntfy(
                    "✅ Intigriti Program Open",
                    f"برنامج {name} على Intigriti مفتوح الآن! روح ابعت تقريرك.",
                )
            elif status_id == 4:  # Suspended
                print("⏳ البرنامج حالياً Suspended (معلق). السكريبت سينتظر حتى يعود Open.")
            elif status_id == 5:  # Closing
                print("⚠️ البرنامج في حالة Closing (قيد الإغلاق).")

    if not found:
        print("⚠️ لم يتم العثور على برنامج TrueLayer في قائمة برامجك.")
        print("👉 تأكد من الضغط على زر Follow في صفحة البرنامج على Intigriti.")
        print("👉 أو تأكد من أن البرنامج ليس خاصًا (Invite-only) ولا تملك صلاحية الوصول إليه.")

if __name__ == "__main__":
    main()
