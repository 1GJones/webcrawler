from bs4 import BeautifulSoup
import requests
from requests.exceptions import RequestException
from urllib.parse import urljoin, urlparse


def crawl_page(base_url, current_url=None, page_data=None):
    """
    Crawls a webpage and extracts its data.
    """
           # Initialize state on the first call
    MAX_PAGES = 50
    
    if page_data is None:
        page_data = {}
        
    if len(page_data) >= MAX_PAGES:
        return page_data
    
    if current_url is None:
       current_url = base_url
       
    #     Normalize the current Url immediatly for consistency
    #  Assuming normalizing the URL is defined elsewhere in the script
    
    base_domain = urlparse(base_url)
    
    current_domain = urlparse(current_url)

    if base_domain.netloc != current_domain.netloc:
       print("skipping (different domain):", current_url)
    
       return page_data
    
    normalize_current = normalize_url(current_url)
    
    if normalize_current in page_data:
        return page_data 
       # Standard recursion base case: stop if the page has already been crawled     

    try: 
       
        html = get_html(current_url)
        data_dict = extract_page_data(html, current_url)
        print(f"Crawled: {current_url}")
        
        # Marked as visited by adding to the shared page_data dictionary.
        page_data[normalize_current] = data_dict
        links = get_urls_from_html(html,current_url)
         # Recursive Case : Find new links and crawl them
        # Assuming extract_page_data or a separate function returns links
        for link in links:    
        # Recursive call passes the same base_url and accumulator(page_data)
            crawl_page(base_url, link, page_data)
    except Exception as e:
          print(f"Failed to crawl {normalize_current}: {e}")
    
    return page_data
    
    
def get_html(url):
    
    """
   Fetches the HTML content of a webpage from the given URL.
   
   Args:
    url (str): The URL of the webpage to fetch.
    
    Returns:
    str: The HTML content as a string if successful.
    
    Raises:
    requests.exceptions.HTTPError: If an HTTP status code is 400 or greater.
    ValueError: If the response content-type is not 'text/html'.
    requests.exceptions.RequestException: For other request-related errors.
    """
    
    # Validate the URL before making the request
    # if not url:
    #     raise ValueError("URL cannot be empty")
    # if not url.startswith(('http://', 'https://')):
    #     raise ValueError("Invalid URL format. URl must start with http:// or https://")
    
    headers = {'User-Agent': 'BootCrawler/1.0'}
    try:
        # Fetch the webpage with the specified headers.
        response = requests.get(url, headers= headers , timeout=10)

        # Raise an exception if the HTTP status code is 400 or greater
        response.raise_for_status()
        
        #check content-type
        content_type = response.headers.get('content-type', '').split(';')[0]
        #Using .split(';')[0] handles cases like 'text/html; charset=UTF-8'
        if 'text/html' not in content_type:
            raise ValueError(f"Invalid content-type: Expected text/html, got {content_type}")
        
        # Return the webpages's HTML if successful
        return response.text
    except RequestException as req_err:
        # Handle other request-related errors (e.g., connection, timeouts)
        raise Exception(f"HTTP error occurred: {req_err}") from req_err

   
def normalize_url(url):
    parsed = urlparse(url)
    netloc = parsed.netloc
    path = parsed.path    # Placeholder for URL normalization logic  
    url = f"{netloc}{path}"
    return url.lower().rstrip('/')

def get_h1_from_html(html):
    soup = BeautifulSoup(html, 'html.parser')
    h1_tag = soup.find('h1')
    return h1_tag.text if h1_tag else None

def get_first_paragraph_from_html(html):
    soup = BeautifulSoup(html, 'html.parser')
    main_tag = soup.find('main')
    if main_tag:
        p_tag = main_tag.find('p')
        if p_tag:
            return p_tag.text
    p_tag = soup.find('p')
    return p_tag.text if p_tag else None

def get_urls_from_html(html, base_url):
    soup = BeautifulSoup(html, 'html.parser')
    urls = []
    for a_tag in soup.find_all('a', href=True):
        href = a_tag['href']
        parsed_href = urlparse(href)
        if parsed_href.netloc == '':
            href = urljoin(base_url, href)
        urls.append(href)
    return urls if urls else []

def get_images_from_html(html, base_url):
    soup = BeautifulSoup(html, 'html.parser')
    images = []
    for img_tag in soup.find_all('img', src=True):
        src = img_tag['src']
        parsed_src = urlparse(src)
        if parsed_src.netloc == '':
          images.append(urljoin(base_url, src))
    return images if images else []

def extract_page_data(html, page_url):
    soup = BeautifulSoup(html, 'html.parser')
    h1 = []
    for h1_tag in soup.find_all('h1'):
        h1.append(h1_tag.text)
    
    first_paragraph = get_first_paragraph_from_html(html)
    outgoing_links = get_urls_from_html(html, page_url)
    images = get_images_from_html(html, page_url)
   
    
    return {
        'url': page_url,
        'h1':h1,
        'first_paragraph': first_paragraph,
        'outgoing_links': outgoing_links,
        'image_urls': images
        
        
    }
    
