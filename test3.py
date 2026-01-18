import pytesseract
from PIL import Image

# Load the image you just created
image = Image.open('test_image.png')

# Try to extract text
text = pytesseract.image_to_string(image)

print("Extracted text:")
print("-" * 20)
print(text)
print("-" * 20)

if text.strip() == "OCR TEST 123":
    print("✅ SUCCESS! OCR is working perfectly!")
else:
    print(f"⚠️  Got: '{text.strip()}' instead")