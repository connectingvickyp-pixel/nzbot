from bs4 import BeautifulSoup

with open("page_content_v8.html", "r") as f:
    soup = BeautifulSoup(f, "html.parser")

target = soup.find(text="XERO LIMITED")
if target:
    parent = target.parent
    for i in range(5):
        if parent:
            print(f"Level {i}: {parent.name} class={parent.get('class')}")
            parent = parent.parent

print("-" * 20)
# Look for NZBN or other labels even if they are hidden/in templates
labels = soup.find_all(text=lambda t: t and ("NZBN" in t or "Expiry" in t))
for label in labels:
    print(f"Found label: {label} in {label.parent.name}")
