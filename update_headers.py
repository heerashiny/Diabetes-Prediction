import os
import re

template_dir = r"c:\Users\lenovo\OneDrive\Desktop\My Project\templates"

# The header for pages without a `.navbar`
mini_header_html = """<!-- DIABETES HEADER -->
<header style="position: sticky; top: 0; z-index: 1000; width: 100%; min-height: 65px; background: rgba(255,255,255,0.95); backdrop-filter: blur(10px); box-shadow: 0 4px 10px rgba(0,0,0,0.05); display: flex; align-items: center; padding: 10px 20px; box-sizing: border-box; margin-bottom: 20px;">
    <a href="{{ url_for('home') }}" style="display: flex; align-items: center; text-decoration: none;">
        <img src="{{ url_for('static', filename='images/diabetes_logo.svg') }}" alt="Diabetes Logo" style="height: 45px; width: 45px; object-fit: contain;">
    </a>
</header>"""

# The header layout for pages with a `.navbar`
navbar_header_html = """<div class="navbar" style="position: sticky; top: 0; z-index: 1000; padding-left: 90px; padding-right: 20px; min-height: 65px; display: flex; align-items: center; justify-content: center; flex-wrap: wrap; box-sizing: border-box; background: rgba(255,255,255,0.9); backdrop-filter: blur(10px); box-shadow: 0 4px 10px rgba(0,0,0,0.05); margin-bottom: 20px;">
    <!-- DIABETES LOGO -->
    <a href="{{ url_for('home') }}" style="position: absolute; left: 20px; top: 10px; text-decoration: none; border: none; padding: 0;">
        <img src="{{ url_for('static', filename='images/diabetes_logo.svg') }}" alt="Diabetes Logo" style="height: 45px; width: 45px; object-fit: contain;">
    </a>"""

clean_old_small = re.compile(
    r'<!-- DIABETES LOGO \(SMALL\) -->\s*<div.*?</div>\s*',
    re.IGNORECASE | re.DOTALL
)

clean_navbar_injection = re.compile(
    r'<div class="navbar" style="position: sticky.*?</a>',
    re.IGNORECASE | re.DOTALL
)

clean_navbar_injection_2 = re.compile(
    r'<div class="navbar"[^>]*>\s*<!-- DIABETES LOGO -->\s*<a .*?</a>',
    re.IGNORECASE | re.DOTALL
)

clean_mini_header = re.compile(
    r'<!-- DIABETES HEADER -->\s*<header.*?</header>\s*',
    re.IGNORECASE | re.DOTALL
)

modified_count = 0

for root, _, files in os.walk(template_dir):
    for f in files:
        if f.endswith('.html'):
            filepath = os.path.join(root, f)
            with open(filepath, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Remove all prior logo/header implementations
            content = clean_old_small.sub('', content)
            content = clean_mini_header.sub('', content)
            
            # Revert modified navbar back to a standard string for a fresh replace
            content = clean_navbar_injection.sub('<div class="navbar">', content)
            content = clean_navbar_injection_2.sub('<div class="navbar">', content)
            
            original_content = content
            
            # Apply updated designs
            if '<div class="navbar">' in content:
                content = content.replace('<div class="navbar">', navbar_header_html, 1)
            else:
                pattern = re.compile(r'(<body[^>]*>)', re.IGNORECASE)
                content = pattern.sub(r'\1\n' + mini_header_html, content, count=1)
            
            if content != original_content:
                modified_count += 1
                
            with open(filepath, 'w', encoding='utf-8') as file:
                file.write(content)

print(f"Updated headers for better spacing and layout across {modified_count} templates.")
