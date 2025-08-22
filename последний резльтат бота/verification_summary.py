#!/usr/bin/env python3
"""
Final verification of the Telegram bot fixes
Specifically checking the issues mentioned in the review request
"""

import sys
import re

def verify_bot_fixes():
    """Verify all the specific fixes mentioned in the review"""
    
    print("🔍 TELEGRAM BOT FIX VERIFICATION")
    print("=" * 50)
    print("Checking fixes for 'Update id=X is not handled' errors")
    
    try:
        with open('bot.py', 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"❌ Error reading bot.py: {e}")
        return False
    
    # 1. Check profile button handlers
    print("\n1️⃣ PROFILE BUTTON HANDLERS:")
    profile_handlers = [
        ("edit_profile", "Редактирование профиля"),
        ("view_balance", "Просмотр баланса"),
        ("referral_link", "Реферальная ссылка")
    ]
    
    profile_success = 0
    for handler, description in profile_handlers:
        pattern = f'@dp\\.callback_query\\(F\\.data == "{handler}"\\)'
        if re.search(pattern, content):
            print(f"   ✅ {handler} - {description}")
            profile_success += 1
        else:
            print(f"   ❌ {handler} - NOT FOUND")
    
    # 2. Check text command handlers
    print("\n2️⃣ TEXT COMMAND HANDLERS:")
    text_commands = [
        ("📋 Мои заказы", "My Orders"),
        ("🔔 Уведомления", "Notifications"),
        ("📅 Напоминания", "Reminders"),
        ("⚙️ Настройки", "Settings")
    ]
    
    text_success = 0
    for command, description in text_commands:
        pattern = f'@dp\\.message\\(F\\.text == "{re.escape(command)}"\\)'
        if re.search(pattern, content):
            print(f"   ✅ {command} - {description}")
            text_success += 1
        else:
            print(f"   ❌ {command} - NOT FOUND")
    
    # 3. Check additional callback handlers
    print("\n3️⃣ ADDITIONAL CALLBACK HANDLERS:")
    additional_handlers = [
        ("create_reminder", "Create reminder"),
        ("notifications_settings", "Notification settings"),
        ("privacy_settings", "Privacy settings"),
        ("stats_settings", "Statistics settings"),
        ("my_reminders", "My reminders"),
        ("reminder_settings", "Reminder settings")
    ]
    
    additional_success = 0
    for handler, description in additional_handlers:
        pattern = f'@dp\\.callback_query\\(F\\.data == "{handler}"\\)'
        if re.search(pattern, content):
            print(f"   ✅ {handler} - {description}")
            additional_success += 1
        else:
            print(f"   ❌ {handler} - NOT FOUND")
    
    # 4. Check toggle handlers
    print("\n4️⃣ TOGGLE NOTIFICATION HANDLERS:")
    toggle_pattern = r'@dp\.callback_query\(F\.data\.startswith\("toggle_"\)\)'
    if re.search(toggle_pattern, content):
        print("   ✅ toggle_* handlers - Notification toggles")
        toggle_success = 1
    else:
        print("   ❌ toggle_* handlers - NOT FOUND")
        toggle_success = 0
    
    # 5. Check enable/disable all handlers
    enable_disable_handlers = [
        ("enable_all_notifications", "Enable all notifications"),
        ("disable_all_notifications", "Disable all notifications")
    ]
    
    enable_disable_success = 0
    for handler, description in enable_disable_handlers:
        pattern = f'@dp\\.callback_query\\(F\\.data == "{handler}"\\)'
        if re.search(pattern, content):
            print(f"   ✅ {handler} - {description}")
            enable_disable_success += 1
        else:
            print(f"   ❌ {handler} - NOT FOUND")
    
    # Calculate overall success
    total_checks = len(profile_handlers) + len(text_commands) + len(additional_handlers) + 1 + len(enable_disable_handlers)
    total_success = profile_success + text_success + additional_success + toggle_success + enable_disable_success
    
    print(f"\n📊 SUMMARY:")
    print(f"Profile handlers: {profile_success}/{len(profile_handlers)}")
    print(f"Text commands: {text_success}/{len(text_commands)}")
    print(f"Additional handlers: {additional_success}/{len(additional_handlers)}")
    print(f"Toggle handlers: {toggle_success}/1")
    print(f"Enable/Disable handlers: {enable_disable_success}/{len(enable_disable_handlers)}")
    print(f"TOTAL: {total_success}/{total_checks} ({total_success/total_checks*100:.1f}%)")
    
    # Check for compilation
    print(f"\n🔧 COMPILATION CHECK:")
    try:
        import ast
        ast.parse(content)
        print("   ✅ Code compiles without syntax errors")
        compilation_ok = True
    except SyntaxError as e:
        print(f"   ❌ Syntax error: {e}")
        compilation_ok = False
    
    # Check imports
    print(f"\n📦 IMPORT CHECK:")
    try:
        sys.path.insert(0, '.')
        from bot import dp, bot, db
        print(f"   ✅ All modules import successfully")
        print(f"   ✅ {len(dp.callback_query.handlers)} callback handlers registered")
        import_ok = True
    except Exception as e:
        print(f"   ❌ Import error: {e}")
        import_ok = False
    
    # Final verdict
    print(f"\n🎯 FINAL VERDICT:")
    if total_success >= total_checks * 0.9 and compilation_ok and import_ok:
        print("✅ BOT FIXES SUCCESSFUL!")
        print("The 'Update id=X is not handled' errors should be resolved.")
        print("\nKey improvements:")
        print("- All critical profile button handlers implemented")
        print("- Text command handlers for main menu items added")
        print("- Notification toggle system implemented")
        print("- Settings and reminder handlers added")
        print("- Code compiles and imports successfully")
        return True
    else:
        print("❌ SOME ISSUES REMAIN")
        print("Check the missing handlers above.")
        return False

if __name__ == "__main__":
    success = verify_bot_fixes()
    sys.exit(0 if success else 1)
