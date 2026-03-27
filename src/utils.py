def safe_extract(element, default="N/A"):
    return element.text.strip() if element else default