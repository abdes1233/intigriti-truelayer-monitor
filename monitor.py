import os
import requests

INTIGRITI_TOKEN = os.environ["INTIGRITI_TOKEN"]
NTFY_TOPIC = os.environ["NTFY_TOPIC"]
NTFY_URL = "https://ntfy.sh"


def send_ntfy(title, message, priority=4, tags="white_check_mark,rocket"):
    url = f"{NTFY_URL}/{NTFY_TOPIC}"

    # الهيدر لازم يكون ASCII / latin-1 فقط بدون إيموجي أو عربي
    safe_title = title.encode("ascii", "ignore").decode("ascii") or "Intigriti Alert"
    headers = {
        "Title": safe_title,
        "Priority": str(priority),
        "Tags": tags,
    }

    # النص (Body) يدعم UTF-8 والعربي والإيموجي عادي
    r = requests.post(url, data=message.encode("utf-8"), headers=headers, timeout=10)
    r.raise_for_status()
    print("ntfy notification sent.")


def main():
    url = "https://api.intigriti.com/external/researcher/v1/programs?limit=500"
    headers = {"Authorization": f"Bearer {INTIGRITI_TOKEN}"}

    r = requests.get(url, headers=headers, timeout=15)
    r.raise_for_status()
    data = r.json()

    programs = data.get("records", [])
    print(f"Total programs accessible: {len(programs)}")

    paid_found = False
    vdp_found = False

    for p in programs:
        name = p.get("name", "")
        handle = p.get("handle", "")
        status = p.get("status", {})
        status_id = status.get("id")
        status_value = status.get("value", "Unknown")

        if handle.lower() == "truelayervdp":
            vdp_found = True
            print(f"(تم تجاهل VDP) {name} | handle: {handle} | status: {status_value}")
            continue

        # نبحث فقط عن البرنامج المدفوع handle == truelayer
        if handle.lower() == "truelayer":
            paid_found = True
            print(f"✅ Found PAID TrueLayer: {name} | handle: {handle} | status: {status_value} (id={status_id})")

            if status_id == 3:  # Open
                send_ntfy(
                    "Intigriti Bounty Open",
                    f"✅ برنامج {name} (المدفوع) على Intigriti مفتوح الآن! روح ابعت تقريرك.",
                )
            elif status_id == 4:  # Suspended
                print("⏳ البرنامج المدفوع حالياً Suspended (معلق).")
            elif status_id == 5:  # Closing
                print("⚠️ البرنامج المدفوع في حالة Closing.")

    if not paid_found:
        print("⚠️ البرنامج المدفوع (handle: truelayer) غير موجود في قائمة الـ API الحالية.")
        if vdp_found:
            print("ℹ️ الموجود حالياً هو VDP فقط (مجاني وغير مطلوب).")
        print("👉 افتح صفحة البرنامج المدفوع على Intigriti واضغط على أيقونة القلب ♡ (Follow) ثم أعد التشغيل.")
        print("   الرابط: https://app.intigriti.com/researcher/programs/truelayer/truelayer/detail")


if __name__ == "__main__":
    main()
