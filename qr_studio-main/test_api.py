import requests
import json

# Backend API URL
API_URL = "http://localhost:5000"

def test_health_check():
    """Test the health check endpoint"""
    print("\n" + "="*50)
    print("Testing Health Check Endpoint")
    print("="*50)
    
    response = requests.get(f"{API_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")

def test_generate_qr():
    """Test QR code generation (base64 response)"""
    print("\n" + "="*50)
    print("Testing QR Code Generation (Base64)")
    print("="*50)
    
    data = {
        "data": "https://www.google.com",
        "size": 256,
        "fg_color": "#000000",
        "bg_color": "#ffffff"
    }
    
    response = requests.post(f"{API_URL}/generate", json=data)
    result = response.json()
    
    print(f"Status Code: {response.status_code}")
    print(f"Success: {result.get('success')}")
    print(f"Message: {result.get('message')}")
    print(f"Data: {result.get('data')}")
    print(f"Size: {result.get('size')}")
    print(f"Image (truncated): {result.get('image')[:50]}...")

def test_download_qr():
    """Test QR code download"""
    print("\n" + "="*50)
    print("Testing QR Code Download")
    print("="*50)
    
    data = {
        "data": "https://www.github.com",
        "size": 512,
        "fg_color": "#1a73e8",
        "bg_color": "#ffffff"
    }
    
    response = requests.post(f"{API_URL}/generate/download", json=data)
    
    if response.status_code == 200:
        filename = "test_qrcode.png"
        with open(filename, 'wb') as f:
            f.write(response.content)
        print(f"Status Code: {response.status_code}")
        print(f"✓ QR Code downloaded successfully as '{filename}'")
        print(f"File size: {len(response.content)} bytes")
    else:
        print(f"Error: {response.json()}")

def test_custom_colors():
    """Test QR code with custom colors"""
    print("\n" + "="*50)
    print("Testing Custom Colors QR Code")
    print("="*50)
    
    data = {
        "data": "https://www.python.org",
        "size": 300,
        "fg_color": "#ff6b6b",
        "bg_color": "#ffe66d"
    }
    
    response = requests.post(f"{API_URL}/generate/download", json=data)
    
    if response.status_code == 200:
        filename = "custom_color_qr.png"
        with open(filename, 'wb') as f:
            f.write(response.content)
        print(f"✓ Custom color QR Code saved as '{filename}'")
    else:
        print(f"Error: {response.json()}")

def test_error_handling():
    """Test error handling with invalid data"""
    print("\n" + "="*50)
    print("Testing Error Handling")
    print("="*50)
    
    # Test with empty data
    data = {"data": ""}
    response = requests.post(f"{API_URL}/generate", json=data)
    print(f"Empty data test - Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test with missing data field
    data = {"size": 256}
    response = requests.post(f"{API_URL}/generate", json=data)
    print(f"\nMissing data field test - Status: {response.status_code}")
    print(f"Response: {response.json()}")

if __name__ == "__main__":
    print("\n" + "="*50)
    print("QR Code Generator API - Test Suite")
    print("="*50)
    print("Make sure the Flask server is running on http://localhost:5000")
    print("="*50)
    
    try:
        # Run all tests
        test_health_check()
        test_generate_qr()
        test_download_qr()
        test_custom_colors()
        test_error_handling()
        
        print("\n" + "="*50)
        print("All tests completed!")
        print("="*50)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to the API server.")
        print("Please make sure the Flask server is running:")
        print("  python app.py")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
