import os
import requests

INTIGRITI_TOKEN = os.environ["INTIGRITI_TOKEN"]
NTFY_TOPIC = os.environ["NTFY_TOPIC"]
NTFY_URL = "https://ntfy.sh"

def send_ntfy(title, message, priority=4, tags="white_check_mark,rocket"):
    url = f"{NTFY_URL}/{NTFY_TOPIC}"
    # الهيدر يجب أن يكون ASCII فقط (بدون إيموجي أو عربي) لتجنب خطأ Unicode
    safe_title = title.encode("ascii", "ignore").decode("ascii") or "Intigriti Alert"
    headers = {
        "Title": safe_title,
        "Priority": str(priority),
        "Tags": tags,
    }
    # نص الرسالة (Body) يدعم العربي والإيموجي بشكل طبيعي
    r = requests.post(url, data=message.encode("utf-8"), headers=headers, timeout=10)
    r.raise_for_status()
    print("✅ ntfy notification sent successfully.")

def main():
    # نطلب 500 برنامج لضمان عدم وجود مشكلة في Pagination
    url = "https://api.intigriti.com/external/researcher/v1/programs?limit=500"
    headers = {"Authorization": f"Bearer {INTIGRITI_TOKEN}"}
    
    try:
        r = requests.get(url, headers=headers, timeout=15)
        r.raise_for_status()
        data = r.json()
        programs = data.get("records", [])
        print(f"🔍 Total programs accessible: {len(programs)}")
        
        paid_found = False
        for p in programs:
            name = p.get("name", "")
            handle = p.get("handle", "")
            status = p.get("status", {})
            status_id = status.get("id")
            status_value = status.get("value", "Unknown")
            
            # نتجاهل برنامج VDP تماماً
            if handle.lower() == "truelayervdp":
                continue
                
            # نبحث حصرياً عن البرنامج المدفوع
            if handle.lower() == "truelayer":
                paid_found = True
                print(f"🎯 Found PAID TrueLayer: {name} | Status: {status_value} (id={status_id})")
                
                if status_id == 3:  # Open
                    send_ntfy(
                        "Intigriti Bounty Open",
                        f"✅ برنامج {name} (المدفوع) مفتوح الآن! روح ابعت تقريرك فوراً."
                    )
                elif status_id == 4:  # Suspended
                    print("⏳ البرنامج المدفوع حالياً Suspended (معلق). ننتظر فتحه.")
                elif status_id == 5:  # Closing
                    print("⚠️ البرنامج في حالة Closing.")
                    
        if not paid_found:
            print("⚠️ البرنامج المدفوع (truelayer) غير موجود في قائمة الـ API.")
            print("👉 تأكد من فتح صفحة البرنامج في Intigriti والضغط على أيقونة القلب ♡ (Follow).")
            
    except Exception as e:
        print(f"❌ Error occurred: {e}")

if __name__ == "__main__":
    main()
