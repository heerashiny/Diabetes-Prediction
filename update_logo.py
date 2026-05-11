import os
import re

template_dir = r"c:\Users\lenovo\OneDrive\Desktop\My Project\templates"

# Regex to match the previously inserted logo block
old_logo_pattern = re.compile(
    r'<!-- DIABETES LOGO -->\s*<div style="position: fixed; top: 15px; left: 15px; width: 120px; z-index: 9999; pointer-events: none;">\s*<img src="\{\{\s*url_for\(\'static\', filename=\'images/diabetes_logo\.svg\'\)\s*\}\}" alt="Diabetes Logo" style="width: 100%; height: auto; border-radius: 18px; box-shadow: [^>]+>\s*</div>\s*',
    re.IGNORECASE | re.MULTILINE
)

# New logo HTML to be injected into the navbar
# Using sticky or absolute positioning relative to the navbar
# Adding padding-left to navbar via inline style prevents overlapping on small screens
new_navbar_html = """<div class="navbar" style="position: sticky; top: 0; z-index: 100; padding-left: 80px; padding-right: 20px;">
    <!-- DIABETES LOGO -->
    <a href="{{ url_for('home') }}" style="position: absolute; left: 20px; top: 50%; transform: translateY(-50%); text-decoration: none; border: none; padding: 0;">
        <img src="{{ url_for('static', filename='images/diabetes_logo.svg') }}" alt="Diabetes Logo" style="height: 45px; width: 45px; object-fit: contain;">
    </a>"""

modified_count = 0

for root, _, files in os.walk(template_dir):
    for f in files:
        if f.endswith('.html'):
            filepath = os.path.join(root, f)
            with open(filepath, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Remove old logo
            content = old_logo_pattern.sub('', content)
            
            # There might be some files already possessing the old logo but using a modified string or multiple spaces. Let's do a fallback cleanup:
            if "<!-- DIABETES LOGO -->" in content and "<div style=\"position: fixed;" in content:
                 content = re.sub(r'<!-- DIABETES LOGO -->\s*<div style="position: fixed;[^>]+>\s*<img[^>]+>\s*</div>', '', content, flags=re.IGNORECASE)

            # Insert new logo into navbar
            # Replace exactly '<div class="navbar">' with our new code
            # Note: We need to avoid doing it if we already injected it in a previous run
            if "padding-left: 80px" not in content and '<div class="navbar">' in content:
                content = content.replace('<div class="navbar">', new_navbar_html)
                modified_count += 1
            elif "<!-- DIABETES LOGO -->" in content and "padding-left: 80px" in content:
                # Already updated navbar
                pass
            
            with open(filepath, 'w', encoding='utf-8') as file:
                file.write(content)

print(f"Removed old logo and injected updated navbar logo into {modified_count} templates.")
