import pytest
import hmac
import hashlib
from app.services.auth import verify_telegram_init_data

def test_verify_telegram_init_data():
    bot_token = "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"
    
    # Create fake initData
    data_dict = {
        "auth_date": "1690000000",
        "query_id": "AAHdF6IQAAAAAN0XohD-abcd",
        "user": '{"id":123456789,"first_name":"Test"}'
    }
    
    # Calculate hash manually
    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(data_dict.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    calc_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    
    # Build raw initData
    raw_init_data = f"auth_date={data_dict['auth_date']}&query_id={data_dict['query_id']}&user={data_dict['user']}&hash={calc_hash}"
    
    # Should fail due to auth_date (expired)
    with pytest.raises(Exception, match="Init data expired"):
        verify_telegram_init_data(raw_init_data, bot_token)
        
    # Test invalid hash
    invalid_init_data = f"auth_date={data_dict['auth_date']}&query_id={data_dict['query_id']}&user={data_dict['user']}&hash=invalidhash"
    with pytest.raises(Exception, match="Invalid hash"):
        verify_telegram_init_data(invalid_init_data, bot_token)
