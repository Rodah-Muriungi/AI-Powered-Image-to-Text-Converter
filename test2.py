from PIL import Image, ImageDraw

# Create a simple image with text
img = Image.new('RGB', (300, 100), color='white')
draw = ImageDraw.Draw(img)
draw.text((50, 40), 'OCR TEST 123', fill='black')

# Save it
img.save('test_image.png')
print("✅ Created: test_image.png")
print("Check if file exists in your folder")