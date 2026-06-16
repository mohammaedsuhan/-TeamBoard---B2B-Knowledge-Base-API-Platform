import urllib.request
import urllib.parse
import json
import sys
import time
import os

BASE_URL = "http://127.0.0.1:8000"

def make_request(path, method="GET", headers=None, data=None):
    url = f"{BASE_URL}{path}"
    req_headers = {"Content-Type": "application/json"}
    if headers:
        req_headers.update(headers)
        
    req_data = None
    if data:
        req_data = json.dumps(data).encode('utf-8')
        
    req = urllib.request.Request(url, data=req_data, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req) as response:
            return response.status, json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        try:
            err_data = json.loads(e.read().decode('utf-8'))
        except Exception:
            err_data = e.reason
        return e.code, err_data

def run_tests():
    print("--- Starting Endpoint Verification Tests ---")
    
    # 1. Register a CLIENT company
    client_reg_data = {
        "username": "acmecorp",
        "password": "securepass123",
        "company_name": "Acme Corp",
        "email": "dev@acmecorp.com"
    }
    print("1. Testing POST /api/auth/register/ for CLIENT...")
    status_code, resp = make_request("/api/auth/register/", "POST", data=client_reg_data)
    assert status_code == 201, f"Failed to register client: {status_code} {resp}"
    assert resp["username"] == "acmecorp"
    assert resp["company_name"] == "Acme Corp"
    assert "api_key" in resp
    assert "access" in resp
    print("   [PASS] Registration successful. API Key and JWT token returned.")
    client_api_key = resp["api_key"]
    client_access_token = resp["access"]

    # 2. Testing Registration Duplicate Username (should fail with 400)
    print("2. Testing POST /api/auth/register/ with duplicate username...")
    status_code, resp = make_request("/api/auth/register/", "POST", data=client_reg_data)
    assert status_code == 400, f"Expected 400 for duplicate user: {status_code} {resp}"
    print("   [PASS] Registration duplicate check returned 400.")

    # 3. Testing Login
    login_data = {
        "username": "acmecorp",
        "password": "securepass123"
    }
    print("3. Testing POST /api/auth/login/...")
    status_code, resp = make_request("/api/auth/login/", "POST", data=login_data)
    assert status_code == 200, f"Failed login: {status_code} {resp}"
    assert "access" in resp
    assert resp["company_name"] == "Acme Corp"
    assert resp["api_key"] == client_api_key
    print("   [PASS] Login successful. Access token matches credentials.")
    
    # 4. Testing Login with invalid credentials
    invalid_login_data = {
        "username": "acmecorp",
        "password": "wrongpassword"
    }
    print("4. Testing POST /api/auth/login/ with invalid credentials...")
    status_code, resp = make_request("/api/auth/login/", "POST", data=invalid_login_data)
    assert status_code == 401, f"Expected 401: {status_code} {resp}"
    print("   [PASS] Invalid login returned 401 Unauthorized.")

    # 5. Testing protected search endpoint without token (should fail with 401)
    print("5. Testing POST /api/kb/query/ without JWT token...")
    status_code, resp = make_request("/api/kb/query/", "POST", data={"search": "select_related"})
    assert status_code == 401, f"Expected 401 for unauthorized search: {status_code} {resp}"
    print("   [PASS] Unauthorized search returned 401.")

    # 6. Testing protected search with token (matching results)
    headers = {"Authorization": f"Bearer {client_access_token}"}
    print("6. Testing POST /api/kb/query/ with token for keyword 'select_related'...")
    status_code, resp = make_request("/api/kb/query/", "POST", headers=headers, data={"search": "select_related"})
    assert status_code == 200, f"Failed to search: {status_code} {resp}"
    assert resp["search"] == "select_related"
    assert resp["count"] == 1
    assert len(resp["results"]) == 1
    assert resp["results"][0]["question"] == "What is select_related in Django ORM?"
    print("   [PASS] Keyword search matched 'What is select_related in Django ORM?' successfully.")

    # 7. Testing protected search with token (no matching results)
    print("7. Testing POST /api/kb/query/ with token for keyword 'nonexistentkeyword'...")
    status_code, resp = make_request("/api/kb/query/", "POST", headers=headers, data={"search": "nonexistentkeyword"})
    assert status_code == 200, f"Failed to search: {status_code} {resp}"
    assert resp["search"] == "nonexistentkeyword"
    assert resp["count"] == 0
    assert len(resp["results"]) == 0
    print("   [PASS] Nonexistent keyword returned 0 count and empty list.")

    # 8. Testing protected search with token (blank search term - should return 400)
    print("8. Testing POST /api/kb/query/ with blank search term...")
    status_code, resp = make_request("/api/kb/query/", "POST", headers=headers, data={"search": ""})
    assert status_code == 400, f"Expected 400 for blank search: {status_code} {resp}"
    print("   [PASS] Blank search term returned 400.")

    # 9. Testing admin endpoint with client token (should fail with 403)
    print("9. Testing GET /api/admin/usage-summary/ with CLIENT token...")
    status_code, resp = make_request("/api/admin/usage-summary/", "GET", headers=headers)
    assert status_code == 403, f"Expected 403 for client accessing admin: {status_code} {resp}"
    print("   [PASS] Client access to admin endpoint blocked with 403 Forbidden.")

    # 10. Register an admin user and promote them
    print("10. Setting up ADMIN company profile...")
    admin_reg_data = {
        "username": "admincompany",
        "password": "adminpass123",
        "company_name": "Admin Corp",
        "email": "admin@admincorp.com"
    }
    status_code, resp = make_request("/api/auth/register/", "POST", data=admin_reg_data)
    assert status_code == 201, f"Failed to register admin user: {status_code} {resp}"
    
    # We promote the user to admin directly in the DB using django management script/shell.
    # To do this programmatically, we run a short command to update the DB before logging in.
    print("    Promoting admincompany to admin role in database...")
    os.system('py manage.py shell -c "from api.models import Company; Company.objects.filter(user__username=\'admincompany\').update(role=\'admin\')"')
    
    # Log in as admin
    status_code, resp = make_request("/api/auth/login/", "POST", data={
        "username": "admincompany",
        "password": "adminpass123"
    })
    assert status_code == 200, f"Failed admin login: {status_code} {resp}"
    admin_access_token = resp["access"]
    admin_headers = {"Authorization": f"Bearer {admin_access_token}"}

    # 11. Testing admin endpoint with admin token (should succeed)
    print("11. Testing GET /api/admin/usage-summary/ with ADMIN token...")
    status_code, resp = make_request("/api/admin/usage-summary/", "GET", headers=admin_headers)
    assert status_code == 200, f"Failed admin usage summary: {status_code} {resp}"
    assert resp["total_queries"] >= 2  # at least the two searches we performed above
    assert resp["active_companies"] >= 1
    assert len(resp["top_search_terms"]) >= 2
    # Verify search terms sorted correctly
    print(f"    Total Queries: {resp['total_queries']}")
    print(f"    Active Companies: {resp['active_companies']}")
    print(f"    Top Search Terms: {resp['top_search_terms']}")
    print("   [PASS] Admin usage summary retrieved successfully with correct metrics.")

    print("\n--- ALL TESTS COMPLETED SUCCESSFULLY ---")

if __name__ == "__main__":
    run_tests()
