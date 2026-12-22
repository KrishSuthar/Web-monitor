import hashlib
import os
import time
import requests

URL = "https://wirelesspsi.streamlit.app/"
BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID_Krish"]
HASH_FILE = "last_hash.txt"


def send_telegram(message):
  api_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
  requests.post(api_url, data={"chat_id": CHAT_ID, "text": message})


def get_page_hash():
  headers = {"User-Agent": "Mozilla/5.0"}
  response = requests.get(URL, headers=headers, timeout=15)
  return hashlib.sha256(response.text.encode("utf-8")).hexdigest()


# Read the previous hash if it exists
old_hash = ""
if os.path.exists(HASH_FILE):
  with open(HASH_FILE, "r") as f:
    old_hash = f.read().strip()

# Check 5 times, 1 minute apart
for i in range(5):
  try:
    current_hash = get_page_hash()

    if not old_hash:
      old_hash = current_hash
      with open(HASH_FILE, "w") as f:
        f.write(current_hash)
      send_telegram(f"✅ 24/7 Monitoring started (every 1 min) for:\n{URL}")
      print("Baseline hash saved.")
    elif current_hash != old_hash:
      old_hash = current_hash
      with open(HASH_FILE, "w") as f:
        f.write(current_hash)
      send_telegram(f"🚨 Website changed!\n{URL}")
      print(f"Check {i+1}: Change detected! Alert sent.")
    else:
      print(f"Check {i+1}: No change.")
  except Exception as e:
    print(f"Check {i+1}: Error - {e}")

  # Wait 60 seconds before the next check (skip waiting after the 5th check)
  if i < 4:
    time.sleep(60)
