#!/usr/bin/env python3
"""
Direct test of callback handlers in the bot
"""

import sys
import re

def analyze_bot_handlers():
    """Analyze bot.py for callback handlers and keyboard callbacks"""
    
    print("🔍 Analyzing bot.py for callback handlers...")
    
    try:
        with open('bot.py', 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"❌ Error reading bot.py: {e}")
        return False
    
    # Find all callback handler registrations
    handler_pattern = r'@dp\.callback_query\(F\.data\s*==\s*["\']([^"\']+)["\']\)'
    startswith_pattern = r'@dp\.callback_query\(F\.data\.startswith\(["\']([^"\']+)["\']\)\)'
    
    exact_handlers = re.findall(handler_pattern, content)
    startswith_handlers = re.findall(startswith_pattern, content)
    
    print(f"✅ Found {len(exact_handlers)} exact match handlers")
    print(f"✅ Found {len(startswith_handlers)} startswith handlers")
    
    # Find all callback_data in keyboards
    callback_data_pattern = r'callback_data=["\']([^"\']+)["\']'
    keyboard_callbacks = re.findall(callback_data_pattern, content)
    
    print(f"✅ Found {len(keyboard_callbacks)} callback_data in keyboards")
    
    # Check critical handlers mentioned in the review
    critical_handlers = [
        "edit_profile",
        "view_balance", 
        "referral_link",
        "create_reminder",
        "notifications_settings",
        "privacy_settings",
        "stats_settings",
        "toggle_new_tasks",
        "toggle_urgent_tasks",
        "enable_all_notifications",
        "disable_all_notifications"
    ]
    
    print("\n🎯 Checking critical handlers:")
    all_handlers = set(exact_handlers)
    
    # Add startswith handlers with wildcard
    for handler in startswith_handlers:
        all_handlers.add(f"{handler}*")
    
    missing_handlers = []
    for handler in critical_handlers:
        found = False
        if handler in exact_handlers:
            found = True
            print(f"✅ {handler}: Found (exact match)")
        elif handler.startswith("toggle_") and any(h.startswith("toggle_") for h in startswith_handlers):
            found = True
            print(f"✅ {handler}: Found (startswith pattern)")
        
        if not found:
            missing_handlers.append(handler)
            print(f"❌ {handler}: NOT FOUND")
    
    # Check if keyboard callbacks have handlers
    print(f"\n📋 Keyboard callbacks coverage:")
    unhandled_callbacks = []
    
    for callback in set(keyboard_callbacks):
        has_handler = False
        
        if callback in exact_handlers:
            has_handler = True
        else:
            # Check startswith patterns
            for pattern in startswith_handlers:
                if callback.startswith(pattern):
                    has_handler = True
                    break
        
        if not has_handler:
            unhandled_callbacks.append(callback)
    
    print(f"✅ {len(keyboard_callbacks) - len(unhandled_callbacks)}/{len(keyboard_callbacks)} callbacks have handlers")
    
    if unhandled_callbacks:
        print(f"❌ Unhandled callbacks ({len(unhandled_callbacks)}):")
        for callback in sorted(unhandled_callbacks)[:10]:  # Show first 10
            print(f"   - {callback}")
        if len(unhandled_callbacks) > 10:
            print(f"   ... and {len(unhandled_callbacks) - 10} more")
    
    # Summary
    print(f"\n📊 SUMMARY:")
    print(f"- Exact handlers: {len(exact_handlers)}")
    print(f"- Startswith handlers: {len(startswith_handlers)}")
    print(f"- Keyboard callbacks: {len(keyboard_callbacks)}")
    print(f"- Missing critical handlers: {len(missing_handlers)}")
    print(f"- Unhandled callbacks: {len(unhandled_callbacks)}")
    
    # Check specific problematic patterns mentioned in review
    print(f"\n🔧 FIXES VERIFICATION:")
    
    # Check for profile handlers
    profile_handlers = ["edit_profile", "view_balance", "referral_link"]
    profile_found = sum(1 for h in profile_handlers if h in exact_handlers)
    print(f"- Profile handlers: {profile_found}/{len(profile_handlers)} ({'✅' if profile_found == len(profile_handlers) else '❌'})")
    
    # Check for notification toggles
    toggle_found = "toggle_" in " ".join(startswith_handlers)
    print(f"- Toggle handlers: {'✅' if toggle_found else '❌'}")
    
    # Check for settings handlers
    settings_handlers = ["notifications_settings", "privacy_settings", "stats_settings"]
    settings_found = sum(1 for h in settings_handlers if h in exact_handlers)
    print(f"- Settings handlers: {settings_found}/{len(settings_handlers)} ({'✅' if settings_found == len(settings_handlers) else '❌'})")
    
    # Check for reminder handlers
    reminder_handlers = ["create_reminder", "my_reminders", "reminder_settings"]
    reminder_found = sum(1 for h in reminder_handlers if h in exact_handlers)
    print(f"- Reminder handlers: {reminder_found}/{len(reminder_handlers)} ({'✅' if reminder_found == len(reminder_handlers) else '❌'})")
    
    success_rate = (len(exact_handlers) + len(startswith_handlers)) / max(len(keyboard_callbacks), 1)
    
    return len(missing_handlers) == 0 and len(unhandled_callbacks) < 5

if __name__ == "__main__":
    print("🚀 Direct Handler Analysis")
    print("=" * 50)
    
    success = analyze_bot_handlers()
    
    if success:
        print("\n🎉 Handler analysis completed successfully!")
        print("The bot appears to have proper callback handlers implemented.")
    else:
        print("\n⚠️  Some issues found in handler implementation.")
        print("Check the missing handlers above.")
    
    print("\n" + "=" * 50)
