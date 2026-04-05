import requests
import json
import os

BASE_URL = "http://127.0.0.1:8000/api"

def verify_system():
    print("--- Starting Full System Verification ---")
    
    # 1. Check if services are running (simple ping)
    try:
        res = requests.get(f"{BASE_URL}/health")
        print(f"Backend Health: {res.status_code}")
    except Exception as e:
        print(f"Backend not reachable: {e}")
        return

    # 2. Test Authentication
    print("Testing Authentication...")
    login_data = {"username": "admin", "password": "IT-Assist-2026"}
    try:
        login_res = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        if login_res.status_code == 200:
            token = login_res.json()["access_token"]
            print("Auth Success: Token retrieved.")
        else:
            print(f"Auth Failed: {login_res.status_code}")
            return
    except Exception as e:
        print(f"Auth Error: {e}")
        return

    # 3. Test Security (Unauthorized access check)
    print("Testing Security...")
    try:
        bad_res = requests.get(f"{BASE_URL}/history")
        if bad_res.status_code == 401:
            print("Security Success: Unauthorized access blocked.")
        else:
            print(f"Security Warning: Unauthorized access allowed ({bad_res.status_code})")
    except:
        pass

    # 4. Test Chat Workflow (RAG)
    print("Testing Chat Workflow...")
    headers = {"Authorization": f"Bearer {token}"}
    chat_data = {"query": "How do I reset my VPN password?"}
    try:
        chat_res = requests.post(f"{BASE_URL}/chat", json=chat_data, headers=headers)
        if chat_res.status_code == 200:
            ans = chat_res.json()
            print(f"Chat Success: Received response (Confidence: {ans['confidence_score']}%)")
            print(f"Response Time: {ans['response_time_ms']}ms")
        else:
            print(f"Chat Failed: {chat_res.status_code} - {chat_res.text}")
    except Exception as e:
        print(f"Chat Error: {e}")

    # 5. Check History
    print("Checking History Persistence...")
    try:
        hist_res = requests.get(f"{BASE_URL}/history", headers=headers)
        if hist_res.status_code == 200:
            count = len(hist_res.json().get("history", []))
            print(f"History Success: Found {count} records.")
        else:
            print(f"History Failed: {hist_res.status_code}")
    except:
        pass

    print("--- Verification Complete ---")

if __name__ == "__main__":
    verify_system()
