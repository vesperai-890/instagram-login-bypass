#!/usr/bin/env python3
"""Instagram login script for GitHub Actions runner"""
import json
import os
import pickle
import sys
import time

def try_login():
    sys.path.insert(0, '/tmp/vesper_venv/lib/python3.14/site-packages')
    from instagrapi import Client
    
    username = os.environ.get('INSTA_USERNAME', 'vesp.ai')
    password = os.environ.get('INSTA_PASSWORD', 'Vesper@890')
    recovery_code = os.environ.get('RECOVERY_CODE', '39927465')
    
    print(f'[*] Attempting login as {username}')
    print(f'[*] Runner IP: ', end='')
    import requests
    try:
        r = requests.get('https://httpbin.org/ip', timeout=5)
        print(r.json().get('origin', 'unknown'))
    except:
        print('unknown')
    
    cl = Client()
    cl.request_timeout = 30
    cl.delay_range = [2, 4]
    cl.set_user_agent('Instagram 269.0.0.18.115 Android (28/9; 420dpi; 1080x1920; Xiaomi/xiaomi; Redmi Note 4X; mido; qcom; en_US)')
    cl.set_device({'manufacturer': 'Xiaomi', 'model': 'Redmi Note 4X', 'android_version': 28, 'android_release': '9.0'})
    
    def challenge_handler(cl, url, settings=None):
        print(f'[!] Challenge: {url}')
        try:
            result = cl.challenge_resolve(url, recovery_code)
            print(f'[+] Resolved: {result}')
            return True
        except Exception as e:
            print(f'[!] Challenge failed: {e}')
            return False
    
    cl.challenge_code_handler = challenge_handler
    
    try:
        cl.login(username, password)
        uid = cl.user_id
        print(f'[+] LOGIN SUCCESS! ID: {uid}')
        info = cl.user_info(uid)
        print(f'[+] Profile: {info.username}')
        print(f'[+] Followers: {info.follower_count}')
        
        # Save session
        with open('session.pkl', 'wb') as f:
            pickle.dump(cl.get_settings(), f)
        
        # Output as JSON for easy parsing
        output = {
            'success': True,
            'user_id': uid,
            'username': info.username,
            'followers': info.follower_count,
            'following': info.following_count,
            'posts': info.media_count,
            'bio': info.biography,
        }
        print(f'VESPER_OUTPUT={json.dumps(output)}')
        return True
    except Exception as e:
        print(f'[-] Error: {str(e)}')
        import traceback
        traceback.print_exc()
        print(f'VESPER_OUTPUT={json.dumps({"success": False, "error": str(e)})}')
        return False

if __name__ == '__main__':
    success = try_login()
    sys.exit(0 if success else 1)
