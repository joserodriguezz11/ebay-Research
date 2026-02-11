from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
import hashlib
import base64

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# eBay Production API credentials
EBAY_APP_ID = os.environ.get('EBAY_APP_ID', 'JoseRodr-MarketWa-PRD-8248fc635-ae4da6e8')
EBAY_API_URL = 'https://svcs.ebay.com/services/search/FindingService/v1'

# VERIFICATION TOKEN - CHANGE THIS to match what you enter in eBay Developer Portal
VERIFICATION_TOKEN = "GSpcfqqZi3tZODfFSC7gUYOfRTUQpfmYlqhrL3LzujGsP8ZCpoRz81uiAzDBY4fe"

# Your endpoint URL (update this to match your actual ngrok URL)
ENDPOINT_URL = "https://prominent-noble-unrubrically.ngrok-free.dev/api/deletion-notification"

@app.route('/api/search', methods=['GET'])
def search_ebay():
    """
    Search eBay for listings based on user query
    """
    print("\n" + "="*50)
    print("NEW SEARCH REQUEST RECEIVED")
    print("="*50)
    
    try:
        print("[1] Getting query parameter from request...")
        query = request.args.get('q', '')
        print(f"[1] ✓ Query received: '{query}'")
        
        if not query:
            print("[1] ✗ ERROR: No query provided")
            return jsonify({'error': 'Search query is required'}), 400
        
        print(f"\n[2] Checking App ID...")
        print(f"[2] App ID configured: {EBAY_APP_ID[:20]}..." if len(EBAY_APP_ID) > 20 else f"[2] App ID: {EBAY_APP_ID}")
        print(f"[2] API URL: {EBAY_API_URL}")
        
        # eBay Finding API parameters
        print("\n[3] Building API parameters...")
        params = {
            'OPERATION-NAME': 'findItemsAdvanced',
            'SERVICE-VERSION': '1.0.0',
            'SECURITY-APPNAME': EBAY_APP_ID,
            'RESPONSE-DATA-FORMAT': 'JSON',
            'REST-PAYLOAD': '',
            'keywords': query,
            'paginationInput.entriesPerPage': '15',
            'paginationInput.pageNumber': '1'
        }
        print(f"[3] ✓ Parameters built successfully")
        
        print("\n[4] Sending request to eBay API...")
        response = requests.get(EBAY_API_URL, params=params, timeout=10)
        print(f"[4] ✓ Response received")
        print(f"[4] Status Code: {response.status_code}")
        
        print("\n[5] Checking for HTTP errors...")
        response.raise_for_status()
        print(f"[5] ✓ No HTTP errors (status is good)")
        
        print("\n[6] Parsing JSON response...")
        data = response.json()
        print(f"[6] ✓ JSON parsed successfully")
        
        print("\n[7] Extracting search result...")
        search_result = data.get('findItemsAdvancedResponse', [{}])[0]
        ack = search_result.get('ack', [''])[0]
        print(f"[7] ✓ Ack value: '{ack}'")
        
        if ack == 'Failure':
            print("[7] ✗ eBay API returned Failure")
            error_message = search_result.get('errorMessage', [{}])[0]
            error_details = error_message.get('error', [{}])[0]
            error_text = error_details.get('message', ['Unknown error'])[0]
            print(f"[7] Error message: {error_text}")
            return jsonify({'error': error_text}), 400
        
        print("\n[8] Extracting items from search results...")
        search_items = search_result.get('searchResult', [{}])[0]
        items = search_items.get('item', [])
        print(f"[8] Number of items found: {len(items)}")
        
        print("\n[9] Formatting results...")
        results = []
        for idx, item in enumerate(items):
            try:
                formatted_item = {
                    'itemId': item.get('itemId', [''])[0],
                    'title': item.get('title', [''])[0],
                    'price': {
                        'value': item.get('sellingStatus', [{}])[0].get('currentPrice', [{}])[0].get('__value__', '0'),
                        'currency': item.get('sellingStatus', [{}])[0].get('currentPrice', [{}])[0].get('@currencyId', 'USD')
                    },
                    'condition': item.get('condition', [{}])[0].get('conditionDisplayName', ['N/A'])[0],
                    'location': item.get('location', [''])[0],
                    'image': item.get('galleryURL', [''])[0],
                    'url': item.get('viewItemURL', [''])[0],
                    'listingType': item.get('listingInfo', [{}])[0].get('listingType', [''])[0],
                    'endTime': item.get('listingInfo', [{}])[0].get('endTime', [''])[0]
                }
                results.append(formatted_item)
            except Exception as item_error:
                print(f"[9] ✗ Error formatting item: {str(item_error)}")
                continue
        
        print(f"\n[10] Returning {len(results)} items")
        return jsonify({
            'success': True,
            'query': query,
            'count': len(results),
            'items': results
        })
        
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'eBay Production Search API'})

@app.route('/api/deletion-notification', methods=['GET', 'POST'])
def deletion_notification():
    """
    Marketplace Account Deletion Notification endpoint
    Handles eBay's hashed verification
    """
    if request.method == 'GET':
        challenge_code = request.args.get('challenge_code')
        
        if challenge_code:
            print(f"\n{'='*60}")
            print("EBAY VERIFICATION REQUEST RECEIVED")
            print(f"{'='*60}")
            print(f"Challenge Code: {challenge_code}")
            print(f"Verification Token: {VERIFICATION_TOKEN}")
            print(f"Endpoint URL: {ENDPOINT_URL}")
            
            # eBay requires: SHA256(challengeCode + verificationToken + endpoint)
            # Concatenate the three parameters in order
            concatenated = challenge_code + VERIFICATION_TOKEN + ENDPOINT_URL
            print(f"\nConcatenated string: {concatenated}")
            
            # Hash with SHA256
            hash_object = hashlib.sha256(concatenated.encode('utf-8'))
            hash_hex = hash_object.hexdigest()
            print(f"SHA256 Hash (hex): {hash_hex}")
            
            # Encode to Base64
            hash_base64 = base64.b64encode(hash_object.digest()).decode('utf-8')
            print(f"Base64 encoded: {hash_base64}")
            
            # Return the response in the format eBay expects
            response_data = {
                "challengeResponse": hash_base64
            }
            
            print(f"\nSending response: {response_data}")
            print(f"{'='*60}\n")
            
            return jsonify(response_data), 200
        else:
            # If no challenge_code, just return the verification token
            print(f"No challenge code - returning verification token: {VERIFICATION_TOKEN}")
            return jsonify({"verificationToken": VERIFICATION_TOKEN}), 200
    
    elif request.method == 'POST':
        # Handle actual deletion notifications
        try:
            data = request.get_json()
            print(f"Received deletion notification: {data}")
            return jsonify({'status': 'received'}), 200
        except Exception as e:
            print(f"Error processing deletion notification: {e}")
            return jsonify({'status': 'error'}), 500

@app.route('/favicon.ico')
def favicon():
    """Prevent favicon 404 errors"""
    return '', 204

@app.route('/')
def index():
    """Root endpoint"""
    return jsonify({
        'message': 'eBay Production Search API',
        'endpoints': {
            '/api/search': 'Search for items (GET with ?q=query)',
            '/api/health': 'Health check',
            '/api/deletion-notification': 'Marketplace account deletion notifications'
        }
    })

if __name__ == '__main__':
    print("Starting eBay Production Search Backend...")
    print(f"Verification Token: {VERIFICATION_TOKEN}")
    print(f"Endpoint URL: {ENDPOINT_URL}")
    print(f"WARNING: You are using the PRODUCTION eBay API - real marketplace data")
    app.run(host='0.0.0.0', port=5000, debug=True)
    
    
    
    
    
    
    
    
    
    
    
# TESTING
    
#     !/usr/bin/env python3
# """
# Simple test script to diagnose eBay API issues
# """
# import requests
# import json

# # Your production App ID
# EBAY_APP_ID = 'JoseRodr-MarketWa-PRD-8248fc635-ae4da6e8'
# EBAY_API_URL = 'https://svcs.ebay.com/services/search/FindingService/v1'

# print("="*60)
# print("eBay API Diagnostic Test")
# print("="*60)
# print(f"\nApp ID: {EBAY_APP_ID}")
# print(f"API URL: {EBAY_API_URL}")

# # Build request
# params = {
#     'OPERATION-NAME': 'findItemsAdvanced',
#     'SERVICE-VERSION': '1.0.0',
#     'SECURITY-APPNAME': EBAY_APP_ID,
#     'RESPONSE-DATA-FORMAT': 'JSON',
#     'REST-PAYLOAD': '',
#     'keywords': 'laptop',
#     'paginationInput.entriesPerPage': '5',
#     'paginationInput.pageNumber': '1'
# }

# print("\nRequest Parameters:")
# for key, value in params.items():
#     print(f"  {key}: {value}")

# print("\n" + "="*60)
# print("Sending request to eBay...")
# print("="*60)

# try:
#     response = requests.get(EBAY_API_URL, params=params, timeout=10)
    
#     print(f"\nStatus Code: {response.status_code}")
#     print(f"\nResponse Headers:")
#     for key, value in response.headers.items():
#         print(f"  {key}: {value}")
    
#     print(f"\n" + "="*60)
#     print("RESPONSE BODY:")
#     print("="*60)
#     print(response.text)
#     print("="*60)
    
#     # Try to parse as JSON
#     if response.status_code == 200:
#         try:
#             data = response.json()
#             print("\n✓ Successfully parsed as JSON")
#             print(f"\nResponse structure:")
#             print(json.dumps(data, indent=2)[:1000])
#         except:
#             print("\n✗ Could not parse response as JSON")
#     else:
#         print(f"\n✗ ERROR: eBay returned status code {response.status_code}")
#         print("\nThis means:")
#         if response.status_code == 500:
#             print("  - eBay's server encountered an error")
#             print("  - Your App ID might be disabled/non-compliant")
#             print("  - OR eBay is having issues")
#         elif response.status_code == 403:
#             print("  - Your App ID is not authorized")
#             print("  - Your keyset might still be non-compliant")
#         elif response.status_code == 401:
#             print("  - Authentication failed")
#             print("  - App ID is invalid or revoked")
        
#         # Try to parse error message
#         try:
#             error_data = response.json()
#             print(f"\nParsed error response:")
#             print(json.dumps(error_data, indent=2))
#         except:
#             print(f"\nRaw error text: {response.text}")

# except Exception as e:
#     print(f"\n✗ Exception occurred: {e}")
#     import traceback
#     traceback.print_exc()

# print("\n" + "="*60)
# print("Test Complete")
# print("="*60)







# API ANALYTICAL STATION 
#!/usr/bin/env python3
# """
# eBay API Usage and Rate Limit Checker

# This script attempts to determine:
# 1. If you're currently rate limited
# 2. How many API calls you can make
# 3. When your rate limit might reset

# Note: eBay doesn't provide a direct API to check usage count,
# so we'll test with minimal API calls and check the response headers.
# """

# import requests
# import json
# from datetime import datetime

# # Your production App ID
# EBAY_APP_ID = 'JoseRodr-MarketWa-PRD-8248fc635-ae4da6e8'
# EBAY_API_URL = 'https://svcs.ebay.com/services/search/FindingService/v1'

# print("="*70)
# print("eBay API Rate Limit & Usage Checker")
# print("="*70)
# print(f"\nApp ID: {EBAY_APP_ID}")
# print(f"Current Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
# print("\n" + "="*70)

# # Test with a minimal search request
# params = {
#     'OPERATION-NAME': 'findItemsAdvanced',
#     'SERVICE-VERSION': '1.0.0',
#     'SECURITY-APPNAME': EBAY_APP_ID,
#     'RESPONSE-DATA-FORMAT': 'JSON',
#     'REST-PAYLOAD': '',
#     'keywords': 'test',  # Simple search to minimize impact
#     'paginationInput.entriesPerPage': '1',  # Request only 1 item
#     'paginationInput.pageNumber': '1'
# }

# print("Testing API access with minimal request...")
# print("(This counts as 1 API call)")
# print("="*70)

# try:
#     response = requests.get(EBAY_API_URL, params=params, timeout=10)
    
#     print(f"\n✓ Response received")
#     print(f"Status Code: {response.status_code}")
    
#     # Check response headers for rate limit info
#     print("\n" + "="*70)
#     print("RESPONSE HEADERS (looking for rate limit info):")
#     print("="*70)
    
#     rate_limit_headers = {}
#     for key, value in response.headers.items():
#         print(f"{key}: {value}")
#         # Look for any rate-limit related headers
#         if any(term in key.lower() for term in ['limit', 'rate', 'quota', 'remaining', 'reset']):
#             rate_limit_headers[key] = value
    
#     if rate_limit_headers:
#         print("\n" + "="*70)
#         print("RATE LIMIT RELATED HEADERS:")
#         print("="*70)
#         for key, value in rate_limit_headers.items():
#             print(f"  {key}: {value}")
#     else:
#         print("\n⚠ No rate limit headers found in response")
#         print("  (eBay Finding API doesn't expose usage in headers)")
    
#     # Check the response
#     print("\n" + "="*70)
#     print("API STATUS:")
#     print("="*70)
    
#     if response.status_code == 200:
#         print("\n✅ SUCCESS - You are NOT rate limited!")
#         print("\nYour API calls are working normally.")
#         print("You can now use your search application.")
        
#         # Try to parse response
#         try:
#             data = response.json()
#             search_result = data.get('findItemsAdvancedResponse', [{}])[0]
#             ack = search_result.get('ack', [''])[0]
            
#             if ack == 'Success':
#                 print(f"\neBay Response: {ack}")
#                 print("✓ API is functioning correctly")
#             else:
#                 print(f"\neBay Response: {ack}")
#         except:
#             pass
            
#     elif response.status_code == 500:
#         # Check if it's a rate limit error
#         try:
#             error_data = response.json()
#             error_msg = error_data.get('errorMessage', [{}])[0]
#             error_details = error_msg.get('error', [{}])[0]
#             error_id = error_details.get('errorId', [''])[0]
#             subdomain = error_details.get('subdomain', [''])[0]
#             message = error_details.get('message', [''])[0]
            
#             if error_id == '10001' and subdomain == 'RateLimiter':
#                 print("\n❌ RATE LIMITED - You have exceeded your API call limit")
#                 print(f"\nError Message: {message}")
#                 print("\nWhat this means:")
#                 print("  • You've made too many API calls")
#                 print("  • Your access is temporarily restricted")
#                 print("  • You need to wait for the limit to reset")
                
#                 print("\n" + "="*70)
#                 print("TYPICAL EBAY RATE LIMITS:")
#                 print("="*70)
#                 print("\nProduction API (Free Tier):")
#                 print("  • Daily Limit: 5,000 calls/day")
#                 print("  • Hourly Limit: May vary by operation")
#                 print("  • Resets: Midnight PST (daily) or hourly")
                
#                 print("\nRecommendations:")
#                 print("  1. Wait 1-2 hours and try again")
#                 print("  2. Use Sandbox for testing (higher limits)")
#                 print("  3. Check eBay Developer Portal for your specific limits")
                
#             else:
#                 print(f"\n❌ API Error {error_id}: {message}")
#                 print("\nThis is NOT a rate limit issue.")
#                 print(f"Error details: {json.dumps(error_details, indent=2)}")
#         except:
#             print(f"\n❌ HTTP 500 Error")
#             print(f"Response: {response.text[:500]}")
    
#     elif response.status_code == 403:
#         print("\n❌ FORBIDDEN - Authentication/Authorization Issue")
#         print("\nPossible causes:")
#         print("  • App ID is invalid or disabled")
#         print("  • Keyset is non-compliant")
#         print("  • You don't have permission for this operation")
        
#     elif response.status_code == 401:
#         print("\n❌ UNAUTHORIZED - Authentication Failed")
#         print("\nPossible causes:")
#         print("  • App ID is incorrect")
#         print("  • App ID has been revoked")
        
#     else:
#         print(f"\n⚠ Unexpected Status Code: {response.status_code}")
#         print(f"Response: {response.text[:500]}")

# except requests.exceptions.Timeout:
#     print("\n❌ Request timed out")
#     print("eBay API is not responding. Try again later.")
    
# except Exception as e:
#     print(f"\n❌ Error: {e}")
#     import traceback
#     traceback.print_exc()

# print("\n" + "="*70)
# print("ABOUT RATE LIMITS:")
# print("="*70)
# print("""
# Unfortunately, eBay's Finding API does not provide:
#   ✗ Current usage count in API responses
#   ✗ Remaining calls available
#   ✗ Exact reset time in headers

# To check your actual usage and limits:
#   1. Go to https://developer.ebay.com/
#   2. Sign in
#   3. Go to "My Account" → "Application Keys"
#   4. Look for your production application
#   5. Check if there's a "Usage" or "Analytics" section

# The only way to know if you're rate limited is to:
#   • Make a test API call (like this script does)
#   • Check if you get error 10001 (rate limit exceeded)
#   • If you get 200 OK, you're not rate limited

# This script has made 1 API call to check your status.
# """)

# print("="*70)
# print("CHECK COMPLETE")
# print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
# print("="*70)