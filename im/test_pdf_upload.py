#!/usr/bin/env python3
"""Test PDF upload to Flask endpoint"""
import requests
import os

# Check if there's a test PDF
test_pdf = None

# Look for any PDF in test_images or create a simple one
search_paths = [
    "data/test_images",
    "data/CASIA2",
    "data/NC16"
]

for path in search_paths:
    if os.path.exists(path):
        for f in os.listdir(path):
            if f.lower().endswith('.pdf'):
                test_pdf = os.path.join(path, f)
                break
    if test_pdf:
        break

if not test_pdf:
    print("No PDF test file found. Creating a simple test PDF...")
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        test_pdf = "test_document.pdf"
        c = canvas.Canvas(test_pdf, pagesize=letter)
        c.drawString(100, 750, "Test PDF Document for Forgery Detection")
        c.drawString(100, 700, "This is a test PDF file to verify document upload functionality.")
        c.save()
        print(f"Created test PDF: {test_pdf}")
    except Exception as e:
        print(f"Cannot create test PDF: {e}")
        print("Skipping PDF test")
        exit(1)

print("=" * 80)
print("TESTING FLASK /DETECT-DOCUMENT ENDPOINT")
print("=" * 80)
print(f"✓ Test PDF: {test_pdf}")

try:
    with open(test_pdf, 'rb') as f:
        files = {'file': f}
        response = requests.post('http://127.0.0.1:5000/detect-document', files=files, timeout=15)
    
    print(f"✓ Response status: {response.status_code}")
    print(f"✓ Response type: {response.headers.get('content-type', 'unknown')}")
    
    if response.status_code == 200:
        print(f"\n✓ SUCCESS")
        print(f"Response length: {len(response.text)} characters")
        if 'error' in response.text.lower():
            print("Response contains error - checking...")
            print(response.text[:500])
    else:
        print(f"✗ Status code: {response.status_code}")
        print(f"Response: {response.text[:500]}")
        
except Exception as e:
    print(f"✗ Error: {e}")

print("=" * 80)
