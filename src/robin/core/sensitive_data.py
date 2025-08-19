import re
from typing import List, Dict, Any

# Placeholder for LLM if needed for more complex entity recognition
# from ..core.llm import get_llm

def extract_credentials(text: str) -> List[str]:
    """
    Extracts potential credentials (emails, usernames, simple password patterns) from text.
    """
    findings = []
    # Email pattern
    emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    findings.extend([f"Email: {e}" for e in emails])

    # Placeholder for more advanced credential patterns (e.g., common username/password formats)
    # This would require more sophisticated regex or LLM-based analysis
    # For now, keeping it simple.
    return findings

def extract_personal_data(text: str) -> List[str]:
    """
    Extracts potential personal data (phone numbers, CPF, RG, names, addresses) from text.
    """
    findings = []
    # Phone number patterns (basic examples, can be expanded)
    phones = re.findall(r'\b(?:\+?55)?(?:[14689][1-9]|2[12478]|3[1234578]|5[1345]|6[1-9]|7[134579]|8[1-8])\d{8,9}\b', text)
    findings.extend([f"Phone: {p}" for p in phones])

    # CPF (Brazilian Individual Taxpayer Registry) - basic pattern
    cpfs = re.findall(r'\d{3}\.\d{3}\.\d{3}-\d{2}', text)
    findings.extend([f"CPF: {c}" for c in cpfs])

    # RG (Brazilian Identity Document) - basic pattern
    rgs = re.findall(r'\d{1,2}\.\d{3}\.\d{3}-\d{1}', text)
    findings.extend([f"RG: {r}" for r in rgs])

    # Names and addresses would typically require more advanced NLP/LLM
    # For now, these are placeholders or would rely on keyword matching.
    return findings

def extract_credit_card_info(text: str) -> List[str]:
    """
    Extracts potential credit card numbers from text.
    (Note: This is highly sensitive and should be handled with extreme care.
    Basic regex patterns are provided for demonstration, but real-world
    detection is complex and requires robust validation.)
    """
    findings = []
    # Visa: 4xxx xxxx xxxx xxxx
    visa = re.findall(r'\b4\d{3}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}\b', text)
    findings.extend([f"Visa Card: {v}" for v in visa])

    # MasterCard: 51-55 xxxx xxxx xxxx xxxx
    mastercard = re.findall(r'\b5[1-5]\d{2}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}\b', text)
    findings.extend([f"MasterCard: {m}" for m in mastercard])

    # American Express: 34|37 xxxx xxxxx xxxx
    amex = re.findall(r'\b3[47]\d{2}[ -]?\d{6}[ -]?\d{5}\b', text)
    findings.extend([f"American Express: {a}" for a in amex])

    # Discover: 6011|644-649|65 xxxx xxxx xxxx
    discover = re.findall(r'\b6(?:011|5\d{2}|4[4-9]\d)[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}\b', text)
    findings.extend([f"Discover Card: {d}" for d in discover])

    return findings

def extract_company_mentions(text: str, company_names: List[str]) -> List[str]:
    """
    Extracts mentions of specific company names from text.
    """
    findings = []
    for company in company_names:
        # Case-insensitive search for company names
        if re.search(re.escape(company), text, re.IGNORECASE):
            findings.append(f"Company Mention: {company}")
    return findings

def extract_db_dump_indicators(text: str) -> List[str]:
    """
    Extracts indicators of database dumps from text.
    This is highly heuristic and would look for common dump keywords/structures.
    """
    findings = []
    # Common SQL dump keywords
    sql_keywords = [
        "CREATE TABLE", "INSERT INTO", "SELECT FROM", "DROP TABLE",
        "phpMyAdmin SQL Dump", "Host:", "Database:", "Table structure for",
        "Dumping data for table", "VALUES ("
    ]
    for keyword in sql_keywords:
        if re.search(re.escape(keyword), text, re.IGNORECASE):
            findings.append(f"DB Dump Indicator: {keyword}")
            break # Only need one indicator to flag it

    # Common database file extensions or patterns
    db_patterns = [
        r'\\.sql\\b', r'\\.db\\b', r'\\.sqlite\\b', r'\\.dump\\b', r'\\.bak\\b',
        r'database dump', r'sql dump'
    ]
    for pattern in db_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            findings.append(f"DB Dump Indicator: {pattern.replace(r'\\b', '').replace(r'\\.', '.')}")
            break
    return findings

def extract_custom_keywords(text: str, keywords: List[str]) -> List[str]:
    """
    Extracts user-defined custom keywords from text.
    """
    findings = []
    for keyword in keywords:
        if re.search(re.escape(keyword), text, re.IGNORECASE):
            findings.append(f"Custom Keyword: {keyword}")
    return findings

def analyze_sensitive_data(
    llm: Any, # Placeholder for LLM instance, not used in current regex-based functions
    scraped_results: Dict[str, str],
    scan_credentials: bool,
    scan_personal_data: bool,
    scan_credit_cards: bool,
    company_names: List[str],
    scan_db_dumps: bool,
    custom_keywords: List[str],
) -> Dict[str, List[str]]:
    """
    Analyzes scraped content for various types of sensitive data.
    """
    all_findings: Dict[str, List[str]] = {
        "Credentials": [],
        "Personal Data": [],
        "Credit Card Info": [],
        "Company Mentions": [],
        "Database Dumps": [],
        "Custom Keywords": [],
    }

    for url, content in scraped_results.items():
        # Combine title and content for analysis
        full_text = content # Assuming content already includes title from scrape_multiple

        if scan_credentials:
            all_findings["Credentials"].extend(extract_credentials(full_text))
        if scan_personal_data:
            all_findings["Personal Data"].extend(extract_personal_data(full_text))
        if scan_credit_cards:
            all_findings["Credit Card Info"].extend(extract_credit_card_info(full_text))
        if company_names:
            all_findings["Company Mentions"].extend(extract_company_mentions(full_text, company_names))
        if scan_db_dumps:
            all_findings["Database Dumps"].extend(extract_db_dump_indicators(full_text))
        if custom_keywords:
            all_findings["Custom Keywords"].extend(extract_custom_keywords(full_text, custom_keywords))

    # Remove duplicates from findings
    for category in all_findings:
        all_findings[category] = list(set(all_findings[category]))

    return all_findings
