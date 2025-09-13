#!/usr/bin/env python3
"""
Test script for API key distribution and management
"""

import os
import sys
from api_key_manager import APIKeyManager

def test_api_key_distribution():
    """Test API key distribution functionality"""
    print("🔑 Testing API Key Distribution System")
    print("=" * 50)
    
    # Initialize API key manager
    api_manager = APIKeyManager()
    
    # Get usage stats
    usage_stats = api_manager.get_usage_stats()
    print(f"📊 Available API Keys: {usage_stats['available_keys']}")
    print(f"📊 Total API Calls: {usage_stats['total_calls']}")
    
    # Test task-specific API key assignment
    tasks = ["clause_extraction", "risk_analysis", "compliance_mapping"]
    
    print("\n🎯 Testing Task-Specific API Key Assignment:")
    for task in tasks:
        api_key = api_manager.get_api_key_for_task(task)
        if api_key:
            print(f"✅ {task}: API key assigned (length: {len(api_key)})")
        else:
            print(f"❌ {task}: No API key available")
    
    # Test balanced API key assignment
    print("\n⚖️ Testing Balanced API Key Assignment:")
    for i in range(5):
        api_key = api_manager.get_balanced_api_key()
        if api_key:
            print(f"✅ Balanced assignment {i+1}: API key assigned")
        else:
            print(f"❌ Balanced assignment {i+1}: No API key available")
    
    # Test random API key assignment
    print("\n🎲 Testing Random API Key Assignment:")
    for i in range(3):
        api_key = api_manager.get_random_api_key()
        if api_key:
            print(f"✅ Random assignment {i+1}: API key assigned")
        else:
            print(f"❌ Random assignment {i+1}: No API key available")
    
    # Get updated usage stats
    updated_stats = api_manager.get_usage_stats()
    print(f"\n📈 Updated Total API Calls: {updated_stats['total_calls']}")
    
    # Show detailed usage stats
    print("\n📋 Detailed Usage Statistics:")
    for key_name, stats in updated_stats['usage_stats'].items():
        if stats['calls'] > 0:
            print(f"  {key_name}: {stats['calls']} calls, last used: {stats['last_used']}")
    
    # Test health status
    print("\n🏥 API Key System Health Status:")
    health_status = api_manager.get_health_status()
    print(f"  Status: {health_status['status']}")
    print(f"  Available Keys: {health_status['available_keys']}/{health_status['total_keys']}")
    
    if health_status['recommendations']:
        print("  Recommendations:")
        for rec in health_status['recommendations']:
            print(f"    - {rec}")
    
    print("\n✅ API Key Distribution Test Completed!")

def test_environment_variables():
    """Test environment variable configuration"""
    print("\n🔧 Testing Environment Variable Configuration")
    print("=" * 50)
    
    api_keys = {
        "GEMINI_API_KEY_1": os.getenv("GEMINI_API_KEY_1"),
        "GEMINI_API_KEY_2": os.getenv("GEMINI_API_KEY_2"),
        "GEMINI_API_KEY_3": os.getenv("GEMINI_API_KEY_3"),
        "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY")
    }
    
    print("📋 Environment Variables Status:")
    for key_name, key_value in api_keys.items():
        if key_value:
            print(f"  ✅ {key_name}: Configured (length: {len(key_value)})")
        else:
            print(f"  ❌ {key_name}: Not configured")
    
    configured_count = sum(1 for v in api_keys.values() if v)
    print(f"\n📊 Total Configured Keys: {configured_count}/4")
    
    if configured_count == 0:
        print("\n⚠️ No API keys configured in environment variables!")
        print("Please set the following environment variables:")
        print("  export GEMINI_API_KEY_1='your_first_api_key'")
        print("  export GEMINI_API_KEY_2='your_second_api_key'")
        print("  export GEMINI_API_KEY_3='your_third_api_key'")
        print("  export GEMINI_API_KEY='your_fallback_api_key'")

def main():
    """Main test function"""
    print("🚀 AI-Powered Contract Compliance System - API Key Test")
    print("=" * 60)
    
    # Test environment variables
    test_environment_variables()
    
    # Test API key distribution
    test_api_key_distribution()
    
    print("\n" + "=" * 60)
    print("🎉 All tests completed!")

if __name__ == "__main__":
    main()
