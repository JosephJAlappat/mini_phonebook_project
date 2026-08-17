import urllib.request
import urllib.parse
import json
import http.cookiejar

BASE = 'http://127.0.0.1:8000'

def make_session():
    cookie_jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookie_jar))
    return opener

def run_auth_tests():
    print("==========================================================")
    print("[TEST] RUNNING USER AUTHENTICATION & VAULT ISOLATION TESTS")
    print("==========================================================")

    session_a = make_session()
    session_b = make_session()

    # 1. Register User A
    user_a_payload = json.dumps({
        'username': 'steve_jobs',
        'password': 'ApplePassword123!',
        'email': 'steve@apple.com',
        'first_name': 'Steve',
        'last_name': 'Jobs'
    }).encode('utf-8')

    req = urllib.request.Request(f'{BASE}/api/auth/register/', data=user_a_payload, headers={'Content-Type': 'application/json'})
    try:
        resp = session_a.open(req)
        data = json.loads(resp.read().decode('utf-8'))
        print(f"[PASS] Registered User A: {data.get('user', {}).get('username')} (Status: {resp.status})")
    except urllib.error.HTTPError as e:
        # If already exists, test login
        print(f"[INFO] User A already exists ({e.code}), logging in instead.")
        login_payload = json.dumps({'username': 'steve_jobs', 'password': 'ApplePassword123!'}).encode('utf-8')
        req = urllib.request.Request(f'{BASE}/api/auth/login/', data=login_payload, headers={'Content-Type': 'application/json'})
        resp = session_a.open(req)
        data = json.loads(resp.read().decode('utf-8'))
        print(f"[PASS] Logged in User A: {data.get('user', {}).get('username')}")

    # 2. Check /api/auth/me/ for User A
    me_resp = session_a.open(f'{BASE}/api/auth/me/')
    me_data = json.loads(me_resp.read().decode('utf-8'))
    assert me_data.get('isAuthenticated') is True
    assert me_data.get('user', {}).get('username') == 'steve_jobs'
    print(f"[PASS] /api/auth/me/ verified for User A: {me_data.get('user', {}).get('display_name')}")

    # 3. Create a private contact for User A
    c_payload = json.dumps({
        'name': 'Steve Wozniak (Private)',
        'phone': '+1 (408) 555-0101',
        'email': 'woz@apple.com',
        'company': 'Apple Computer Inc.',
        'category': 'VIP'
    }).encode('utf-8')
    c_req = urllib.request.Request(f'{BASE}/api/contacts/', data=c_payload, headers={'Content-Type': 'application/json'})
    c_resp = session_a.open(c_req)
    c_data = json.loads(c_resp.read().decode('utf-8'))
    woz_id = c_data.get('id')
    print(f"[PASS] Created private contact for User A: ID={woz_id}, Name='{c_data.get('name')}', Owner='{c_data.get('owner_name')}'")

    # 4. Register / Login User B
    user_b_payload = json.dumps({
        'username': 'tim_cook',
        'password': 'CookPassword123!',
        'email': 'tim@apple.com',
        'first_name': 'Tim',
        'last_name': 'Cook'
    }).encode('utf-8')

    req_b = urllib.request.Request(f'{BASE}/api/auth/register/', data=user_b_payload, headers={'Content-Type': 'application/json'})
    try:
        resp_b = session_b.open(req_b)
        data_b = json.loads(resp_b.read().decode('utf-8'))
        print(f"[PASS] Registered User B: {data_b.get('user', {}).get('username')} (Status: {resp_b.status})")
    except urllib.error.HTTPError as e:
        print(f"[INFO] User B already exists ({e.code}), logging in instead.")
        login_b = json.dumps({'username': 'tim_cook', 'password': 'CookPassword123!'}).encode('utf-8')
        req_b = urllib.request.Request(f'{BASE}/api/auth/login/', data=login_b, headers={'Content-Type': 'application/json'})
        resp_b = session_b.open(req_b)
        data_b = json.loads(resp_b.read().decode('utf-8'))
        print(f"[PASS] Logged in User B: {data_b.get('user', {}).get('username')}")

    # 5. Check User B contacts - MUST NOT SEE USER A's contact
    b_contacts_resp = session_b.open(f'{BASE}/api/contacts/')
    b_contacts = json.loads(b_contacts_resp.read().decode('utf-8'))
    assert not any(c['id'] == woz_id for c in b_contacts), "SECURITY VIOLATION: User B saw User A's private contact!"
    print(f"[PASS] Vault Isolation Verified: User B has {len(b_contacts)} contacts and cannot see User A's contact!")

    # 6. Create a contact for User B
    b_c_payload = json.dumps({
        'name': 'Phil Schiller (Tim Vault)',
        'phone': '+1 (408) 555-0202',
        'company': 'Apple Fellow',
        'category': 'Work'
    }).encode('utf-8')
    b_c_req = urllib.request.Request(f'{BASE}/api/contacts/', data=b_c_payload, headers={'Content-Type': 'application/json'})
    b_c_resp = session_b.open(b_c_req)
    b_c_data = json.loads(b_c_resp.read().decode('utf-8'))
    phil_id = b_c_data.get('id')
    print(f"[PASS] Created private contact for User B: ID={phil_id}, Name='{b_c_data.get('name')}'")

    # 7. Check User A contacts - MUST NOT SEE USER B's contact
    a_contacts_resp = session_a.open(f'{BASE}/api/contacts/')
    a_contacts = json.loads(a_contacts_resp.read().decode('utf-8'))
    assert not any(c['id'] == phil_id for c in a_contacts), "SECURITY VIOLATION: User A saw User B's private contact!"
    assert any(c['id'] == woz_id for c in a_contacts), "User A should see their own contact!"
    print(f"[PASS] Vault Isolation Verified: User A has {len(a_contacts)} contacts and cannot see User B's contact!")

    # 8. Test Logout for User A
    logout_req = urllib.request.Request(f'{BASE}/api/auth/logout/', data=b'{}', headers={'Content-Type': 'application/json'})
    logout_resp = session_a.open(logout_req)
    print(f"[PASS] Logged out User A (Status: {logout_resp.status})")

    # 9. Verify /api/auth/me/ after logout
    after_me_resp = session_a.open(f'{BASE}/api/auth/me/')
    after_me = json.loads(after_me_resp.read().decode('utf-8'))
    assert after_me.get('isAuthenticated') is False
    print(f"[PASS] /api/auth/me/ confirms user is now unauthenticated (isAuthenticated: False)")

    # Cleanup test contacts
    c_del = urllib.request.Request(f'{BASE}/api/contacts/{phil_id}/', method='DELETE')
    session_b.open(c_del)

    login_a = json.dumps({'username': 'steve_jobs', 'password': 'ApplePassword123!'}).encode('utf-8')
    session_a.open(urllib.request.Request(f'{BASE}/api/auth/login/', data=login_a, headers={'Content-Type': 'application/json'}))
    session_a.open(urllib.request.Request(f'{BASE}/api/contacts/{woz_id}/', method='DELETE'))

    print("\n==========================================================")
    print("[PASS] ALL AUTHENTICATION & VAULT ISOLATION TESTS PASSED!")
    print("==========================================================")

if __name__ == '__main__':
    run_auth_tests()
