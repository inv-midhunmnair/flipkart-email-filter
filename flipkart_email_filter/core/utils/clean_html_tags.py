from bs4 import BeautifulSoup

def html_to_clean_text(html_body: str) -> str:
    """
    Convert HTML email body to clean text suitable for regex parsing.
    Preserves line breaks for better readability.
    """
    soup = BeautifulSoup(html_body, "html.parser")

    # Replace <br> and <p> with newlines so we keep structure
    for br in soup.find_all(["br", "p"]):
        br.insert_before("\n")

    # Extract clean text
    cleaned_text = soup.get_text(separator="\n", strip=True)

    # Optional: normalize multiple newlines
    cleaned_text = "\n".join(line.strip() for line in cleaned_text.splitlines() if line.strip())

    return cleaned_text
