# This is your first OCR file
print("Hello! Testing if Python works...")

# Try to import required packages
try:
    import pytesseract
    print("✅ pytesseract imported successfully")
except:
    print("❌ Could not import pytesseract")

try:
    from PIL import Image
    print("✅ PIL/Image imported successfully")
except:
    print("❌ Could not import PIL/Image")