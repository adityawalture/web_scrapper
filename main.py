from src.scraper import scrape_universities, scrape_courses
from src.cleaner import clean_universities, clean_courses
from src.exporter import export_to_excel

def main():
    print("--- University Scraper ---")
    universities = scrape_universities()
    courses = scrape_courses(universities)

    print("Cleaning data...")
    universities = clean_universities(universities)
    courses = clean_courses(courses)

    print("Exporting data...")
    export_to_excel(universities, courses)
    print("Done.")

if __name__ == "__main__":
    main()