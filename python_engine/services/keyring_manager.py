import keyring

SERVICE_NAME = "NexusDatasetReports"
KEY_NAME = "gemini_api_key"

def set_api_key(key: str) -> bool:
    try:
        keyring.set_password(SERVICE_NAME, KEY_NAME, key)
        return True
    except Exception as e:
        print(f"[Keyring] Error setting API key: {e}")
        return False

def get_api_key() -> str | None:
    try:
        return keyring.get_password(SERVICE_NAME, KEY_NAME)
    except Exception as e:
        print(f"[Keyring] Error getting API key: {e}")
        return None

def delete_api_key() -> bool:
    try:
        keyring.delete_password(SERVICE_NAME, KEY_NAME)
        return True
    except Exception:
        return False
