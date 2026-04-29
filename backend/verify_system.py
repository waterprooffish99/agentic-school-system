import requests
import json

BASE_URL = "http://localhost:8000"
TEST_EMAIL = "principal@alphatest.edu"
TEST_PASSWORD = "Test1234!"
TEST_TENANT_ID = "school-alpha-test" # This should match your seeded data

def run_test_case(name: str, func) -> bool:
    try:
        print(f"Running test: {name}...")
        func()
        print(f"[PASS] {name}")
        return True
    except Exception as e:
        print(f"[FAIL] {name} - {e}")
        return False

def authenticate_and_get_token() -> str:
    login_url = f"{BASE_URL}/v1/auth/login"
    login_data = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD,
        "tenant_id": TEST_TENANT_ID,
    }
    response = requests.post(login_url, json=login_data)
    response.raise_for_status()
    token = response.json()["access_token"]
    return token

def test_attendance_endpoint(token: str):
    headers = {"Authorization": f"Bearer {token}", "X-Tenant-ID": TEST_TENANT_ID}
    response = requests.get(f"{BASE_URL}/v1/attendance", headers=headers)
    response.raise_for_status()
    data = response.json()
    assert isinstance(data, list), "Expected a list for attendance records"
    print(f"  Attendance records fetched: {len(data)}")

def test_finance_transactions_endpoint(token: str):
    headers = {"Authorization": f"Bearer {token}", "X-Tenant-ID": TEST_TENANT_ID}
    response = requests.get(f"{BASE_URL}/v1/finance/transactions", headers=headers)
    response.raise_for_status()
    data = response.json()
    assert isinstance(data, list), "Expected a list for finance transactions"
    print(f"  Finance transactions fetched: {len(data)}")

def test_students_endpoint(token: str):
    headers = {"Authorization": f"Bearer {token}", "X-Tenant-ID": TEST_TENANT_ID}
    response = requests.get(f"{BASE_URL}/v1/students", headers=headers)
    response.raise_for_status()
    data = response.json()
    assert isinstance(data, list), "Expected a list for students"
    print(f"  Students fetched: {len(data)}")

def test_academics_classes_endpoint(token: str):
    headers = {"Authorization": f"Bearer {token}", "X-Tenant-ID": TEST_TENANT_ID}
    response = requests.get(f"{BASE_URL}/v1/academics/classes", headers=headers)
    response.raise_for_status()
    data = response.json()
    assert isinstance(data, list), "Expected a list for academic classes"
    print(f"  Academic classes fetched: {len(data)}")

def main():
    print("Starting deep system validation...")
    overall_status = True
    auth_token = None

    # Test authentication first
    try:
        print("Authenticating to API...")
        auth_token = authenticate_and_get_token()
        print("[PASS] Authentication successful")
    except Exception as e:
        print(f"[FAIL] Authentication failed - {e}")
        overall_status = False

    if auth_token:
        overall_status &= run_test_case(
            "Attendance API", lambda: test_attendance_endpoint(auth_token)
        )
        overall_status &= run_test_case(
            "Finance API", lambda: test_finance_transactions_endpoint(auth_token)
        )
        overall_status &= run_test_case(
            "Students API", lambda: test_students_endpoint(auth_token)
        )
        overall_status &= run_test_case(
            "Academics API", lambda: test_academics_classes_endpoint(auth_token)
        )
    else:
        print("Skipping API tests due to authentication failure.")
        overall_status = False

    print("Deep system validation complete.")
    if overall_status:
        print("Overall status: ALL TESTS PASSED ✅")
    else:
        print("Overall status: SOME TESTS FAILED ❌")

if __name__ == "__main__":
    main()
