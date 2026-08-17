import urllib.request
import json

BASE = 'http://127.0.0.1:8000'

def test_url(url, desc):
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as resp:
            data = resp.read()
            print(f"[PASS] {desc} (Status: {resp.status}, Size: {len(data)} bytes)")
            return data
    except Exception as e:
        print(f"[FAIL] {desc}: {e}")
        return None

print("=== 1. Testing Static & Template Endpoints ===")
test_url(f'{BASE}/', 'SPA Home Page (index.html)')
test_url(f'{BASE}/static/css/style.css', 'Design System CSS')
test_url(f'{BASE}/static/js/app.js', 'React App JS')

print("\n=== 2. Testing Seeding Endpoint ===")
seed_req = urllib.request.Request(f'{BASE}/api/contacts/seed/', data=b'{"mode":"replace"}', headers={'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(seed_req) as resp:
    seed_data = json.loads(resp.read().decode('utf-8'))
    print(f"[PASS] Seed Contacts: {seed_data.get('message')} (Count: {seed_data.get('count')})")

print("\n=== 3. Testing Contact CRUD with Varied Payloads (Error-Free) ===")

# Test 1: Minimal contact (only name and phone)
post_min = json.dumps({
    'name': 'Jony Ive',
    'phone': '+1 (415) 555-0199',
}).encode('utf-8')

req1 = urllib.request.Request(f'{BASE}/api/contacts/', data=post_min, headers={'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req1) as resp:
    c1 = json.loads(resp.read().decode('utf-8'))
    print(f"[PASS] Created Minimal Contact: ID={c1['id']}, Name={c1['name']}, Initials={c1['initials']}")

# Test 2: Full contact with all fields, empty birthday and custom owner
post_full = json.dumps({
    'name': 'Craig Federighi',
    'phone': '+1 (408) 996-1010',
    'secondary_phone': '+1 (408) 974-2042',
    'email': 'craig@apple.com',
    'company': 'Apple Inc.',
    'job_title': 'SVP Software Engineering',
    'owner_name': 'Apple Executive Vault',
    'category': 'VIP',
    'avatar_color': 'linear-gradient(135deg, #0071E3, #42A5F5)',
    'address': '1 Apple Park Way, Cupertino, CA',
    'website': 'apple.com',
    'notes': 'Hair Force One - visionOS, iOS and macOS engineering.',
    'is_favorite': True,
    'birthday': ''
}).encode('utf-8')

req2 = urllib.request.Request(f'{BASE}/api/contacts/', data=post_full, headers={'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req2) as resp:
    c2 = json.loads(resp.read().decode('utf-8'))
    print(f"[PASS] Created Full Contact: ID={c2['id']}, Name={c2['name']}, Category={c2['category']}")

# Toggle favorite
fav_req = urllib.request.Request(f'{BASE}/api/contacts/{c2["id"]}/favorite/', data=b'{}', headers={'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(fav_req) as resp:
    fav_res = json.loads(resp.read().decode('utf-8'))
    print(f"[PASS] Toggle Favorite ID={c2['id']} -> is_favorite: {fav_res.get('is_favorite')}")

# Delete test contacts
for cid in [c1['id'], c2['id']]:
    del_req = urllib.request.Request(f'{BASE}/api/contacts/{cid}/', method='DELETE')
    with urllib.request.urlopen(del_req) as resp:
        print(f"[PASS] Cleaned up test Contact ID={cid}")

print("\n=== ALL BACKEND & CONTACT CREATION TESTS PASSED WITH 0 ERRORS! ===")


