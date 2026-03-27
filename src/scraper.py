import uuid
import time
import urllib.parse
import re
from playwright.sync_api import sync_playwright

HEADERS = {"User-Agent": "Mozilla/5.0"}

UNIVERSITY_URLS = [
    "https://www.amrita.edu/",
    "https://www.saveetha.com/",
    "https://www.cuchd.in/",
    "https://www.amity.edu/"

]

def get_discipline(course_name):
    """Classifies a course into a discipline based on keywords."""
    name = course_name.lower()
    if any(kw in name for kw in ["tech", "engineering", "mechanical", "electrical", "civil", "computer"]):
        return "Engineering"
    if any(kw in name for kw in ["science", "physic", "chem", "bio", "math", "b.sc"]):
        return "Science"
    if any(kw in name for kw in ["arts", "history", "lith", "philosophy", "sociology", "b.a"]):
        return "Arts"
    if any(kw in name for kw in ["bus", "mba", "management", "commerce", "account"]):
        return "Business & Management"
    if any(kw in name for kw in ["med", "mbbs", "pharm", "dental", "nurs"]):
        return "Medical & Health"
    return "Other"


def find_courses_url(page, base_url):
    """Dynamically finds the most likely URL for the academic course list."""
    keywords = ["courses", "undergraduate", "degrees", "admissions", "study", "academic programs", "programmes", "admission"]
    links = page.query_selector_all("a")
    candidates = []
    
    for link in links:
        try:
            text = (link.inner_text() or "").strip().lower()
            href = (link.get_attribute("href") or "").strip()
            if not href.startswith("http"):
                href = urllib.parse.urljoin(base_url, href)
            
            score = 0
            for kw in keywords:
                if kw in text: score += 10
                if kw in href.lower(): score += 5
            
            if score > 0:
                candidates.append({"url": href, "score": score, "text": text})
        except:
            continue
            
    if not candidates: return base_url
    candidates.sort(key=lambda x: x["score"], reverse=True)
    return candidates[0]["url"]


def extract_course_details(page):
    """Deep scrapes fees, duration, and eligibility from a course page."""
    details = {
        "fees": "N/A",
        "duration": "N/A",
        "eligibility": "N/A"
    }
    
    try:
        content = page.inner_text("body")
        lower_content = content.lower()
        
        # 1. Extract Duration (e.g., "3 years", "four-year")
        duration_match = re.search(r"(\d+|one|two|three|four|five)\s*(-| )?year(s)?", lower_content)
        if duration_match:
            details["duration"] = duration_match.group(0).strip().capitalize()
            
        # 2. Extract Fees (e.g., "£9,250", "$60,000", "₹1,50,000", "Rs. 2,00,000")
        # Look for currency symbols followed by numbers
        fee_match = re.search(r"([£\$₹]|usd|gbp|inr|rs\.?)\s*(\d{1,3}(,\d{2,3})*)", lower_content)
        if fee_match:
            details["fees"] = fee_match.group(0).strip().upper()
            
        # 3. Extract Eligibility (First sentence after "Requirements" or "Criteria")
        eligibility_keywords = ["entry requirements", "eligibility", "criteria", "admission requirements"]
        for kw in eligibility_keywords:
            if kw in lower_content:
                idx = lower_content.find(kw)
                # Take next 100 characters as a snippet
                snippet = content[idx:idx+200].replace("\n", " ")
                # Try to clean up the snippet (up to first period or enough words)
                details["eligibility"] = snippet.strip() + "..."
                break

    except Exception as e:
        print(f"  Warning: Error extracting details: {e}")
        
    return details


def scrape_universities():
    print("Starting deep dynamic university scraping with Playwright...")
    universities = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(user_agent=HEADERS["User-Agent"])
        page = context.new_page()

        for url in UNIVERSITY_URLS:
            try:
                print(f"Scraping University: {url}")
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                courses_url = find_courses_url(page, url)
                name = page.title().split('|')[0].strip() or "N/A"
                
                content = page.content().lower()
                # Prioritize specific Indian domains first to avoid false positives with .edu
                if ".in" in url or "india" in content:
                    country = "India"
                elif ".ac.uk" in url or ".org.uk" in url or "united kingdom" in content or " uk " in content:
                    country = "United Kingdom"
                elif ".edu" in url or "united states" in content or " usa " in content:
                    country = "USA"
                else:
                    country = "N/A"
                
                city = "N/A"
                indian_cities = ["bhopal", "pilani", "chennai", "pune", "mumbai", "delhi", "bangalore", "hyderabad", "kolkata"]
                name_lower = name.lower()
                
                if "oxford" in name_lower: city = "Oxford"
                elif "cambridge" in name_lower: city = "Cambridge"
                elif "stanford" in name_lower: city = "Stanford"
                elif "harvard" in name_lower: city = "Cambridge"
                elif "london" in name_lower: city = "London"
                else:
                    for c in indian_cities:
                        if c in name_lower or c in content:
                            city = c.capitalize()
                            break

                universities.append({
                    "university_id": str(uuid.uuid4())[:8],
                    "university_name": name,
                    "country": country,
                    "city": city,
                    "website": url,
                    "courses_url": courses_url
                })

            except Exception as e:
                print(f"Error scraping {url}: {e}")
                continue

        browser.close()

    print(f"Successfully scraped {len(universities)} universities.")
    return universities


def scrape_courses(universities):
    print(f"Deep scraping courses for {len(universities)} universities...")
    courses = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(user_agent=HEADERS["User-Agent"])
        page = context.new_page()

        for uni in universities:
            try:
                print(f"Navigating to course listing: {uni['courses_url']}")
                page.goto(uni["courses_url"], wait_until="domcontentloaded", timeout=60000)
                
                # Extract potential course links
                links = page.query_selector_all("a")
                course_links = []
                for link in links:
                    txt = (link.inner_text() or "").strip()
                    href = link.get_attribute("href")
                    if href and not href.startswith("http"):
                        href = urllib.parse.urljoin(uni["courses_url"], href)
                    
                    if 10 < len(txt) < 80 and any(kw in txt.lower() for kw in ["science", "arts", "engineering", "history", "mathematics", "degree", "program"]):
                        if (txt, href) not in course_links:
                            course_links.append((txt, href))

                # Limit to 3 real courses per university for the deep scrape to keep it fast
                for name, href in course_links[:3]:
                    print(f"  Deep scraping course: {name}")
                    try:
                        page.goto(href, wait_until="domcontentloaded", timeout=30000)
                        details = extract_course_details(page)
                        
                        courses.append({
                            "course_id": str(uuid.uuid4())[:8],
                            "university_id": uni["university_id"],
                            "course_name": name,
                            "discipline": get_discipline(name),
                            "level": "Undergraduate" if "undergraduate" in uni["courses_url"].lower() or "undergraduate" in href.lower() else "Varies",
                            "duration": details["duration"],
                            "fees": details["fees"],
                            "eligibility": details["eligibility"]
                        })
                    except Exception as e:
                        print(f"    Error scraping {name}: {e}")
                        continue

            except Exception as e:
                print(f"Error scraping courses for {uni['university_name']}: {e}")
                continue

        browser.close()

    print(f"Finished deep scrape. Total courses: {len(courses)}")
    return courses