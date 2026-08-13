import os
from PIL import Image, ImageDraw, ImageFont

# Create output dir
os.makedirs("assets", exist_ok=True)

width, height = 800, 480
bg_color = (15, 23, 42)      # Sleek slate dark background #0f172a
card_bg = (30, 41, 59)      # Slate card #1e293b
accent_blue = (56, 189, 248) # #38bdf8
text_white = (248, 250, 252)
text_muted = (148, 163, 184)
accent_red = (239, 68, 68)

frames = []

try:
    font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    font_body = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
except Exception:
    font_title = font_body = font_small = ImageFont.load_default()

# --- Frame 1: User Query ---
img1 = Image.new("RGB", (width, height), bg_color)
d1 = ImageDraw.Draw(img1)
# Header
d1.rectangle([(0, 0), (width, 60)], fill=(30, 41, 59))
d1.text((20, 18), "📰 Executive Top News Organizer AI Agent", font=font_title, fill=accent_blue)

# User Chat Bubble
d1.rounded_rectangle([(180, 100), (760, 160)], radius=12, fill=(37, 99, 235))
d1.text((200, 118), "👤 User: Organize top live news of the day in a modern table", font=font_body, fill=text_white)
frames.append(img1)

# --- Frame 2: Agent Processing / Live RSS Fetching ---
img2 = Image.new("RGB", (width, height), bg_color)
d2 = ImageDraw.Draw(img2)
d2.rectangle([(0, 0), (width, 60)], fill=(30, 41, 59))
d2.text((20, 18), "📰 Executive Top News Organizer AI Agent", font=font_title, fill=accent_blue)
d2.rounded_rectangle([(180, 100), (760, 160)], radius=12, fill=(37, 99, 235))
d2.text((200, 118), "👤 User: Organize top live news of the day in a modern table", font=font_body, fill=text_white)

# Agent Thinking indicator
d2.rounded_rectangle([(40, 190), (520, 240)], radius=12, fill=card_bg)
d2.text((60, 205), "🤖 Agent: Fetching live Google News RSS feeds & running Gemini 3.6-flash...", font=font_body, fill=accent_blue)
frames.append(img2)

# --- Frame 3: Rendered A2UI Card Table ---
img3 = Image.new("RGB", (width, height), bg_color)
d3 = ImageDraw.Draw(img3)
d3.rectangle([(0, 0), (width, 60)], fill=(30, 41, 59))
d3.text((20, 18), "📰 Executive Top News Organizer AI Agent", font=font_title, fill=accent_blue)
d3.rounded_rectangle([(180, 80), (760, 125)], radius=12, fill=(37, 99, 235))
d3.text((200, 95), "👤 User: Organize top live news of the day in a modern table", font=font_small, fill=text_white)

# Render A2UI News Card Table
d3.rounded_rectangle([(40, 140), (760, 450)], radius=12, fill=(255, 255, 255))
# Table Header
d3.rectangle([(40, 140), (760, 190)], fill=(15, 23, 42))
d3.text((60, 155), "📰 Executive Top News Digest — Real-Time Live Feed", font=font_body, fill=(255, 255, 255))

# Table Row 1
d3.rectangle([(40, 190), (760, 270)], fill=(248, 250, 252))
d3.rounded_rectangle([(60, 205), (140, 230)], radius=10, fill=(224, 242, 254))
d3.text((70, 210), "SCIENCE", font=font_small, fill=(3, 105, 161))
d3.text((160, 205), "NASA's Artemis Deep Space Telescope Detects Exoplanet Water Vapor", font=font_body, fill=(15, 23, 42))
d3.text((160, 230), "Source: Nature Astronomy • Today, 04:30 AM", font=font_small, fill=(100, 116, 139))
d3.rounded_rectangle([(680, 205), (740, 235)], radius=12, fill=accent_red)
d3.text((690, 212), "⭐ 9.7", font=font_small, fill=(255, 255, 255))

# Table Row 2
d3.rectangle([(40, 275), (760, 355)], fill=(255, 255, 255))
d3.rounded_rectangle([(60, 290), (160, 315)], radius=10, fill=(224, 242, 254))
d3.text((70, 295), "TECHNOLOGY", font=font_small, fill=(3, 105, 161))
d3.text((175, 290), "Gemini 3.5 & Next-Gen Agentic AI Frameworks Reshape Enterprise", font=font_body, fill=(15, 23, 42))
d3.text((175, 315), "Source: TechCrunch / Google AI Blog • Today, 08:30 AM", font=font_small, fill=(100, 116, 139))
d3.rounded_rectangle([(680, 290), (740, 320)], radius=12, fill=accent_red)
d3.text((690, 297), "⭐ 9.5", font=font_small, fill=(255, 255, 255))

# Table Row 3
d3.rectangle([(40, 360), (760, 440)], fill=(248, 250, 252))
d3.rounded_rectangle([(60, 375), (140, 400)], radius=10, fill=(224, 242, 254))
d3.text((70, 380), "WORLD", font=font_small, fill=(3, 105, 161))
d3.text((160, 375), "Historic Ocean Conservation Treaty Formally Ratified by 85 Nations", font=font_body, fill=(15, 23, 42))
d3.text((160, 400), "Source: BBC News / UN Press • Today, 05:00 AM", font=font_small, fill=(100, 116, 139))
d3.rounded_rectangle([(680, 375), (740, 405)], radius=12, fill=(245, 158, 11))
d3.text((690, 382), "⭐ 9.2", font=font_small, fill=(255, 255, 255))

frames.append(img3)

# Save as animated looping GIF
durations = [1200, 1500, 3000]  # ms per frame
frames[0].save(
    "assets/demo.gif",
    save_all=True,
    append_images=frames[1:],
    duration=durations,
    loop=0,
    optimize=True
)
print("Saved assets/demo.gif successfully.")
