import os
import re

template_dir = r"c:\Users\lenovo\OneDrive\Desktop\My Project\templates"

floating_logo_html = """<!-- DIABETES LOGO (SMALL) -->
<div style="position: fixed; top: 15px; left: 15px; height: 45px; width: 45px; z-index: 9999; pointer-events: none;">
    <img src="{{ url_for('static', filename='images/diabetes_logo.svg') }}" alt="Diabetes Logo" style="height: 100%; width: 100%; object-fit: contain; border-radius: 50%; box-shadow: 0 2px 5px rgba(0,0,0,0.3);">
</div>"""

navbar_logo_html = """<div class="navbar" style="position: sticky; top: 0; z-index: 100; padding-left: 80px; padding-right: 20px; min-height: 50px; display: flex; align-items: center; justify-content: center; box-sizing: border-box;">
    <!-- DIABETES LOGO -->
    <a href="{{ url_for('home') }}" style="position: absolute; left: 20px; top: 50%; transform: translateY(-50%); text-decoration: none; border: none; padding: 0;">
        <img src="{{ url_for('static', filename='images/diabetes_logo.svg') }}" alt="Diabetes Logo" style="height: 45px; width: 45px; object-fit: contain;">
    </a>"""

# Cleanup regexes
clean_old_large = re.compile(
    r'<!-- DIABETES LOGO -->\s*<div style="position: fixed; top: 15px; left: 15px; width: 120px;.*?</div>\s*',
    re.IGNORECASE | re.DOTALL
)

clean_old_small = re.compile(
    r'<!-- DIABETES LOGO \(SMALL\) -->\s*<div.*?</div>\s*',
    re.IGNORECASE | re.DOTALL
)

clean_navbar_injection = re.compile(
    r'<div class="navbar" style="position: sticky; top: 0; z-index: 100; padding-left: 80px; padding-right: 20px;">\s*<!-- DIABETES LOGO -->\s*<a .*?</a>',
    re.IGNORECASE | re.DOTALL
)

clean_navbar_injection_2 = re.compile(
    r'<div class="navbar"[^>]*>\s*<!-- DIABETES LOGO -->\s*<a .*?</a>',
    re.IGNORECASE | re.DOTALL
)

for root, _, files in os.walk(template_dir):
    for f in files:
        if f.endswith('.html'):
            filepath = os.path.join(root, f)
            with open(filepath, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Clean up all previous injections
            content = clean_old_large.sub('', content)
            content = clean_old_small.sub('', content)
            
            # Revert navbar back to standard
            content = clean_navbar_injection_2.sub('<div class="navbar">', content)
            
            # Ensure no stray <!-- DIABETES LOGO --> comments
            content = content.replace("<!-- DIABETES LOGO -->", "")
            
            # Now we have a clean slate.
            
            if '<div class="navbar">' in content:
                # Add navbar logo
                content = content.replace('<div class="navbar">', navbar_logo_html, 1)
            else:
                # Add floating small logo for non-navbar pages right after <body ...>
                pattern = re.compile(r'(<body[^>]*>)', re.IGNORECASE)
                content = pattern.sub(r'\1\n' + floating_logo_html, content, count=1)
                
            with open(filepath, 'w', encoding='utf-8') as file:
                file.write(content)

print("Applied smart small logo logic to all templates.")
