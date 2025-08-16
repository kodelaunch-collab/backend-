#!/usr/bin/env python3
"""
Test script to verify Indian Standard Time functionality
"""
from datetime import datetime, timezone, timedelta

def test_ist_time():
    """Test Indian Standard Time functions"""
    
    # Indian Standard Time (UTC+5:30)
    IST_TIMEZONE = timezone(timedelta(hours=5, minutes=30))
    
    def get_indian_time():
        """Get current time in Indian Standard Time"""
        return datetime.now(IST_TIMEZONE)
    
    # Test current time
    current_utc = datetime.now(timezone.utc)
    current_ist = get_indian_time()
    
    print("=== Indian Standard Time Test ===")
    print(f"Current UTC time: {current_utc}")
    print(f"Current IST time: {current_ist}")
    print(f"Time difference: {current_ist - current_utc}")
    print(f"IST timezone: {IST_TIMEZONE}")
    
    # Test with a specific time
    test_time = datetime(2024, 1, 15, 10, 30, 0, tzinfo=IST_TIMEZONE)
    print(f"\nTest time in IST: {test_time}")
    print(f"Test time in UTC: {test_time.astimezone(timezone.utc)}")
    
    # Test database format
    print(f"\nIST time for database: {current_ist}")
    print(f"IST time ISO format: {current_ist.isoformat()}")
    print(f"IST time timestamp: {current_ist.timestamp()}")

if __name__ == "__main__":
    test_ist_time()
