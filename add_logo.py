import os
import re

template_dir = r"c:\Users\lenovo\OneDrive\Desktop\My Project\templates"
static_dir = r"c:\Users\lenovo\OneDrive\Desktop\My Project\static\images"

svg_content = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="100%" height="auto">
    <!-- Black background to make white text and pink glow visible -->
    <rect width="200" height="200" fill="#000000" rx="30"/>
    <defs>
        <filter id="pinkGlow" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="6" result="blur1" />
            <feGaussianBlur stdDeviation="10" result="blur2" />
            <feMerge>
                <feMergeNode in="blur2" />
                <feMergeNode in="blur1" />
                <feMergeNode in="SourceGraphic" />
            </feMerge>
        </filter>
    </defs>
    <!-- Outer Glow -->
    <circle cx="100" cy="100" r="75" stroke="#ff80ff" stroke-width="5" fill="none" filter="url(#pinkGlow)"/>
    <!-- Inner bright white stroke -->
    <circle cx="100" cy="100" r="75" stroke="#ffffff" stroke-width="2" fill="none"/>
    <!-- Diabetes text -->
    <text x="50%" y="54%" text-anchor="middle" dominant-baseline="middle" fill="#ffffff" font-family="'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="34" font-weight="300" letter-spacing="1">Diabetes</text>
</svg>"""

# Save SVG
with open(os.path.join(static_dir, "diabetes_logo.svg"), "w", encoding="utf-8") as f:
    f.write(svg_content)

print("Created diabetes_logo.svg")

logo_html = """
<!-- DIABETES LOGO -->
<div style="position: fixed; top: 15px; left: 15px; width: 120px; z-index: 9999; pointer-events: none;">
    <img src="{{ url_for('static', filename='images/diabetes_logo.svg') }}" alt="Diabetes Logo" style="width: 100%; height: auto; border-radius: 18px; box-shadow: 0 4px 10px rgba(0,0,0,0.3);">
</div>
"""

# Process all HTML files
pattern = re.compile(r'(<body[^>]*>)', re.IGNORECASE)
modified_count = 0

for root, _, files in os.walk(template_dir):
    for f in files:
        if f.endswith('.html'):
            filepath = os.path.join(root, f)
            with open(filepath, 'r', encoding='utf-8') as file:
                content = file.read()
            
            if "<!-- DIABETES LOGO -->" not in content and "<body" in content.lower():
                new_content = pattern.sub(r'\1' + '\n' + logo_html, content, count=1)
                with open(filepath, 'w', encoding='utf-8') as file:
                    file.write(new_content)
                modified_count += 1

print(f"Added logo to {modified_count} templates.")
