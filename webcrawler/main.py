import sys

from crawl import get_html,crawl_page, normalize_url, extract_page_data

def main():
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
    if len(sys.argv) > 2:
        print("too many arguments provided")
        sys.exit(1)
    else: 
        base_url = sys.argv[1]
        
    try:
        page_content = crawl_page(base_url)
        print(f"The number of pages found :{len(page_content)}")
        
    except Exception as e:
        print(f"An error occurred during crawling: {e}")
        return 1
    
    for url, data in page_content.items():
        print(url, "->", data["h1"])
        break  # just show one 

if __name__ == "__main__":
    main()
                               