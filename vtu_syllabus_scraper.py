import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re

BASE_URL = "https://vtucircle.com/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; VTUSyllabusScraper/1.0; +https://github.com/yourusername)"
}
DELAY_BETWEEN_REQUESTS = 1  # seconds

def get_soup(url):
    """Fetches a URL and returns a BeautifulSoup object, with error handling and delay."""
    try:
        time.sleep(DELAY_BETWEEN_REQUESTS)
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None

def get_branches(main_url):
    """Scrapes the main syllabus page for all branch links and names."""
    soup = get_soup(main_url)
    branches = []
    if not soup:
        return branches
    # Find all branch links from homepage (look for common branch patterns)
    branch_patterns = [
        r"/first-year/", r"/cse-ise/", r"/aiml-ds/", r"/ece/", r"/mech/", r"/civil/", r"/ise/", r"/eee/", r"/te/", r"/bt/", r"/ch/", r"/ml/", r"/ae/"
    ]
    for a in soup.select("a"):
        href = a.get("href")
        name = a.text.strip()
        if href and any(re.search(pat, href, re.I) for pat in branch_patterns):
            # Clean branch name from link or text
            branch_name = name if name else href.split("/")[1].replace("-", " ").upper()
            if href.startswith("http"):
                branches.append({"name": branch_name, "url": href})
            else:
                branches.append({"name": branch_name, "url": "https://vtucircle.com" + href})
    return branches

def get_semesters(branch_url):
    """Scrapes a branch page for semester/year links."""
    soup = get_soup(branch_url)
    semesters = []
    if not soup:
        return semesters
    for a in soup.select("a[href*='syllabus/']"):
        href = a.get("href")
        name = a.text.strip()
        if href and name and re.search(r'(Semester|Year)', name, re.I):
            semesters.append({"name": name, "url": href if href.startswith("http") else BASE_URL + href})
    return semesters

def get_courses(semester_url):
    """Scrapes a semester page for course links."""
    soup = get_soup(semester_url)
    courses = []
    if not soup:
        return courses
    for a in soup.select("a[href*='syllabus/']"):
        href = a.get("href")
        name = a.text.strip()
        if href and name and re.search(r'(Course|Syllabus)', name, re.I):
            courses.append({"name": name, "url": href if href.startswith("http") else BASE_URL + href})
    return courses

def parse_course(course_url, branch, semester):
    """Scrapes a course page for all required details."""
    soup = get_soup(course_url)
    if not soup:
        return []
    # Extract course code and name
    course_code = ""
    course_name = ""
    h1 = soup.find("h1")
    if h1:
        match = re.match(r"([A-Z0-9\-]+)\s*-\s*(.+)", h1.text.strip())
        if match:
            course_code, course_name = match.groups()
        else:
            course_name = h1.text.strip()
    # Extract units
    units = []
    for unit_section in soup.find_all("div", class_=re.compile("unit", re.I)):
        unit_number = ""
        unit_title = ""
        unit_content = ""
        unit_hours = ""
        # Try to extract unit number and title
        h2 = unit_section.find("h2")
        if h2:
            unit_title = h2.text.strip()
            match = re.match(r"Unit\s*(\d+):?\s*(.*)", unit_title, re.I)
            if match:
                unit_number = match.group(1)
                unit_title = match.group(2)
        # Extract content and hours
        content_p = unit_section.find("p")
        if content_p:
            unit_content = content_p.text.strip()
        hours_span = unit_section.find("span", class_=re.compile("hours", re.I))
        if hours_span:
            unit_hours = hours_span.text.strip()
        units.append({
            "unit_number": unit_number,
            "unit_title": unit_title,
            "unit_content": unit_content,
            "unit_hours": unit_hours
        })
    # Extract outcomes
    outcomes = []
    outcome_section = soup.find("div", class_=re.compile("outcome", re.I))
    if outcome_section:
        for li in outcome_section.find_all("li"):
            outcome_number = ""
            outcome_description = li.text.strip()
            match = re.match(r"(\d+)\.?\s*(.*)", outcome_description)
            if match:
                outcome_number = match.group(1)
                outcome_description = match.group(2)
            outcomes.append({
                "outcome_number": outcome_number,
                "outcome_description": outcome_description
            })
    # Extract references
    references = []
    ref_section = soup.find("div", class_=re.compile("reference", re.I))
    if ref_section:
        for li in ref_section.find_all("li"):
            ref_text = li.text.strip()
            # Try to split title and author
            parts = ref_text.split(" by ")
            if len(parts) == 2:
                reference_title, reference_author = parts
            else:
                reference_title = ref_text
                reference_author = ""
            references.append({
                "reference_title": reference_title,
                "reference_author": reference_author
            })
    # If no units found, try alternative parsing
    if not units:
        for h2 in soup.find_all("h2"):
            if "unit" in h2.text.lower():
                unit_number = ""
                unit_title = h2.text.strip()
                match = re.match(r"Unit\s*(\d+):?\s*(.*)", unit_title, re.I)
                if match:
                    unit_number = match.group(1)
                    unit_title = match.group(2)
                unit_content = ""
                next_p = h2.find_next_sibling("p")
                if next_p:
                    unit_content = next_p.text.strip()
                units.append({
                    "unit_number": unit_number,
                    "unit_title": unit_title,
                    "unit_content": unit_content,
                    "unit_hours": ""
                })
    # Build rows for DataFrame
    rows = []
    max_len = max(len(units), len(outcomes), len(references), 1)
    for i in range(max_len):
        row = {
            "branch": branch,
            "semester": semester,
            "course_code": course_code,
            "course_name": course_name,
            "unit_number": units[i]["unit_number"] if i < len(units) else "",
            "unit_title": units[i]["unit_title"] if i < len(units) else "",
            "unit_content": units[i]["unit_content"] if i < len(units) else "",
            "unit_hours": units[i]["unit_hours"] if i < len(units) else "",
            "outcome_number": outcomes[i]["outcome_number"] if i < len(outcomes) else "",
            "outcome_description": outcomes[i]["outcome_description"] if i < len(outcomes) else "",
            "reference_title": references[i]["reference_title"] if i < len(references) else "",
            "reference_author": references[i]["reference_author"] if i < len(references) else "",
        }
        rows.append(row)
    return rows

def main():
    all_rows = []
    branches = get_branches(BASE_URL)
    print(f"Found {len(branches)} branches.")
    branch_count = 0
    course_count = 0
    unit_count = 0
    for branch in branches:
        branch_count += 1
        branch_soup = get_soup(branch["url"])
        if not branch_soup:
            continue
        # Find all course links in the branch page
        course_links = []
        for a in branch_soup.find_all("a"):
            href = a.get("href")
            text = a.text.strip()
            # Heuristic: course links often contain course codes or syllabus/subject keywords
            if href and (re.search(r"[A-Z]{2,}\d{2,}", href) or "syllabus" in href or "subject" in href or "course" in href):
                if href.startswith("http"):
                    course_links.append({"name": text, "url": href})
                else:
                    course_links.append({"name": text, "url": "https://vtucircle.com" + href})
        # If no course links found, parse the branch page itself
        if not course_links:
            course_rows = parse_course(branch["url"], branch["name"], "")
            if course_rows:
                course_count += 1
                unit_count += len(course_rows)
                all_rows.extend(course_rows)
        else:
            for course in course_links:
                course_rows = parse_course(course["url"], branch["name"], "")
                if course_rows:
                    course_count += 1
                    unit_count += len(course_rows)
                    all_rows.extend(course_rows)
    # Save to CSV
    df = pd.DataFrame(all_rows, columns=[
        "branch", "semester", "course_code", "course_name",
        "unit_number", "unit_title", "unit_content", "unit_hours",
        "outcome_number", "outcome_description",
        "reference_title", "reference_author"
    ])
    df.to_csv("vtu_all_branches_syllabus.csv", index=False)
    print(f"Scraping complete.")
    print(f"Branches scraped: {branch_count}")
    print(f"Courses scraped: {course_count}")
    print(f"Units scraped: {unit_count}")

if __name__ == "__main__":
    main()
