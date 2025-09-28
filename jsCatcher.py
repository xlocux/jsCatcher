#!/usr/bin/env python
# -*- coding: utf-8 -*-
# JsCatcher 
# By Locu

# Auto-install required packages
def install_required_packages():
    import subprocess
    import sys
    try:
        import pip
    except ImportError:
        print("Installing pip...")
        subprocess.check_call([sys.executable, "-m", "ensurepip"])
    
    required_packages = ["requests", "beautifulsoup4", "lxml", "six", "jsbeautifier", "requests-file"]
    if sys.version_info[0] < 3:
        required_packages.append("futures")
        
    for package in required_packages:
        try:
            __import__(package.split(">=")[0])
        except ImportError:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])

install_required_packages()

# Import libraries
import os
import sys
import argparse
import requests
import fileinput
from bs4 import BeautifulSoup
try:
    # Python 3
    from urllib.parse import urljoin, urlparse
except ImportError:
    # Python 2
    from urlparse import urljoin, urlparse
from requests.packages.urllib3.exceptions import InsecureRequestWarning

# Import threading library
try:
    import concurrent.futures
except ImportError:
    # For Python 2
    from concurrent import futures as concurrent_futures
    concurrent.futures = concurrent_futures

# Python 2 compatibility
if sys.version_info[0] < 3:
    try:
        reload(sys)  # Python 2
    except NameError:
        from importlib import reload  # Python 3
        reload(sys)
    sys.setdefaultencoding('utf8')

# Command line Arguments
parser = argparse.ArgumentParser(description='JsCatcher - Extract and analyze JavaScript files from websites')
parser.add_argument('-u', '--url', help='Input a: URL', action='store')
parser.add_argument('-l', '--list', help='Input a: URL list', action='store')
parser.add_argument('-d', '--download', help='Download javascript files (it is also possible to specify the download path)', action='store')
parser.add_argument('-o', '--output', help='Save javascript link to file', action='store')
parser.add_argument('-r', '--retire', help='Run Retire against downloaded javascripts (An output file .json is required)', action='store')
parser.add_argument('-t', '--threads', help='Number of threads to use (default: 10)', type=int, default=10)

if len(sys.argv)<2:
	print('eg: python %s -l url.list -d /url/' % sys.argv[0])
	args = parser.parse_args(['-h'])
else:
	args = parser.parse_args()

def parser_error(errmsg):

    print('Usage: python %s [Options] use -h for help' % sys.argv[0])
    print('Error: %s' % errmsg)
    sys.exit()

#check url protocols
def check_input(url):
	if url.startswith(('http://', 'https://')):
		if url.endswith('/'):
			return url
		else:
			return (url+'/')
	else:
		print('Error: protocol is missing (http,https)')
		sys.exit(1)


def send_request(url):
    """
    Fetch a URL and extract all JavaScript links
    Returns a list of tuples (js_uri, jslink, original_url)
    """
    try:
        requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
        r = requests.get(url, timeout=5, stream=True, verify=False)
        data = r.text
        soup = BeautifulSoup(data, 'lxml')
        js_links = []
        
        for n in soup.find_all('script'):
            jslink = n.get('src')
            if jslink is not None:
                uri = urljoin(url, jslink)
                js_links.append((uri, jslink, url))
                
        return js_links
    except requests.exceptions.RequestException as e:
        print("Error requesting {}: {}".format(url, str(e)))
        return []

def process_js_link(js_data):
    """Process a single JavaScript link"""
    uri, jslink, url = js_data
    try:
        print(uri)
        if args.download:
            domain = urlparse(url).hostname
            try:
                req = requests.get(uri, timeout=5, stream=True, verify=False)
                path = os.path.join(args.download, domain, (jslink.split('/')[-1].split('?')[0]))
                js = req.text
                if not os.path.exists(args.download + '/' + domain):
                    os.makedirs(args.download + '/' + domain)
                with open(path, 'wb') as f:
                    if sys.version_info[0] >= 3 and isinstance(js, str):
                        f.write(js.encode('utf-8'))
                    else:
                        f.write(js)
            except requests.exceptions.RequestException as e:
                print("Error downloading {}: {}".format(uri, str(e)))
                
        elif args.output:
            try:
                with open(args.output, 'a') as output:
                    output.write(uri + '\n')
            except Exception as e:
                print("Failed writing to file {}: {}".format(args.output, str(e)))
    except Exception as e:
        print("Error processing {}: {}".format(uri, str(e)))

def main():
    """Main function to handle command line arguments and run the tool"""
    if args.output:
        open(args.output, 'w').close()

    urls_to_process = []
    
    if args.url:
        uri = check_input(args.url)
        urls_to_process.append(uri)

    if args.list:
        try:
            with open(args.list, 'r') as f:
                url_list = filter(None, f.read().splitlines())
                for url in url_list:
                    uri = check_input(url)
                    urls_to_process.append(uri)
        except Exception as e:
            print("Error reading URL list: {}".format(str(e)))
    
    # Use ThreadPoolExecutor for multithreading
    all_js_links = []
    
    # First, collect all JS links from all URLs
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.threads) as executor:
        future_to_url = {executor.submit(send_request, url): url for url in urls_to_process}
        for future in concurrent.futures.as_completed(future_to_url):
            js_links = future.result()
            all_js_links.extend(js_links)
    
    # Then process all JS links
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.threads) as executor:
        list(executor.map(process_js_link, all_js_links))
    
    if args.retire:
        retire_cmd = 'retire --path ' + args.download + ' --outputformat json --outputpath ' + args.retire
        print("Running: {}".format(retire_cmd))
        os.system(retire_cmd)

if __name__ == "__main__":
    main()

