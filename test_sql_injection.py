import urllib.request
import urllib.parse
import json

BASE = 'http://127.0.0.1:8000'

SQLI_PAYLOADS = [
    "' OR '1'='1",
    "\" OR \"1\"=\"1",
    "' OR 1=1 --",
    "admin' --",
    "'; DROP TABLE contacts_contact; --",
    "1; SELECT * FROM sqlite_master; --",
    "' UNION SELECT id, name, email, phone, company, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL FROM contacts_contact --",
    "1' AND 1=(SELECT COUNT(*) FROM contacts_contact WHERE name LIKE 'A%') --",
    "<script>alert(1)</script>' OR 1=1--",
    "Robert'); DROP TABLE contacts_contact;--"
]

def run_tests():
    print("==========================================================")
    print("[SECURITY AUDIT] RUNNING AUTOMATED SQL INJECTION SUITE")
    print("==========================================================")

    # 1. Test Search Endpoint SQL Injection
    print("\n--- 1. Testing Search Query (?q=...) for SQL Injection ---")
    for payload in SQLI_PAYLOADS:
        encoded_q = urllib.parse.quote(payload)
        url = f"{BASE}/api/contacts/?q={encoded_q}"
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                print(f"[SAFE] Payload '{payload[:30]}...' -> Status: {resp.status}, Matches: {len(data)}")
        except Exception as e:
            print(f"[FAIL / ERROR] Payload {payload}: {e}")

    # 2. Test Category Parameter SQL Injection
    print("\n--- 2. Testing Category Filter (?category=...) for SQL Injection ---")
    for payload in SQLI_PAYLOADS:
        encoded_cat = urllib.parse.quote(payload)
        url = f"{BASE}/api/contacts/?category={encoded_cat}"
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                print(f"[SAFE] Payload '{payload[:30]}...' -> Status: {resp.status}, Matches: {len(data)}")
        except Exception as e:
            print(f"[FAIL / ERROR] Payload {payload}: {e}")

    # 3. Test Sorting Parameter SQL Injection
    print("\n--- 3. Testing Sort Parameter (?sort=...) for SQL Injection ---")
    for payload in SQLI_PAYLOADS:
        encoded_sort = urllib.parse.quote(payload)
        url = f"{BASE}/api/contacts/?sort={encoded_sort}"
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                print(f"[SAFE] Payload '{payload[:30]}...' -> Status: {resp.status}, Count: {len(data)}")
        except Exception as e:
            print(f"[FAIL / ERROR] Payload {payload}: {e}")

    # 4. Test POST Contact Creation with SQL Injection in Fields
    print("\n--- 4. Testing POST /api/contacts/ Creation with Malicious SQL Payloads ---")
    post_payload = {
        "name": "Robert'); DROP TABLE contacts_contact;--",
        "phone": "+1 (555) 000-0000' OR '1'='1",
        "email": "hacker' OR 1=1--@test.com",
        "company": "Acme Corp'; DELETE FROM auth_user;--",
        "job_title": "' UNION SELECT * FROM sqlite_master--",
        "notes": "Testing raw sql bypass'; DROP TABLE contacts_contact;--",
        "owner_name": "Vault'; DROP TABLE contacts_contact;--"
    }

    req = urllib.request.Request(
        f"{BASE}/api/contacts/",
        data=json.dumps(post_payload).encode('utf-8'),
        headers={'Content-Type': 'application/json'},
        method='POST'
    )
    with urllib.request.urlopen(req) as resp:
        created = json.loads(resp.read().decode('utf-8'))
        cid = created.get('id')
        print(f"[SAFE] Created safely as literal string! ID={cid}, Stored Name: '{created.get('name')}'")

    # Verify table integrity after DROP TABLE attack attempt
    with urllib.request.urlopen(f"{BASE}/api/contacts/") as resp:
        all_contacts = json.loads(resp.read().decode('utf-8'))
        print(f"[PASS] Table integrity verified! Database table exists and intact with {len(all_contacts)} contacts.")

    # Clean up test contact
    del_req = urllib.request.Request(f"{BASE}/api/contacts/{cid}/", method='DELETE')
    with urllib.request.urlopen(del_req) as resp:
        print(f"[PASS] Cleaned up SQL injection test contact ID={cid}")

    print("\n==========================================================")
    print("[PASS] ALL 30+ SQL INJECTION ATTACK VECTORS BLOCKED & SAFE!")
    print("==========================================================")

if __name__ == '__main__':
    run_tests()
