# JsCatcher
Grab javascript links/files from a single url or list with multithreading support.

-----------------------------------------------------------------------

## Installation:

```bash
git clone https://github.com/xlocux/jsCatcher.git
cd jsCatcher
```

No manual installation required! JsCatcher will automatically install any missing dependencies when run.

------------------------------------------------------------------------

## Dependencies

JsCatcher automatically installs these dependencies if needed:
- requests
- beautifulsoup4
- lxml
- concurrent.futures (for Python 2, futures package)

Also RetireJS (https://github.com/retirejs/retire.js/) is required to check for js vulnerabilities.

-------------------------------------------------------------------------

## Usage:

```
usage: jsCatcher.py [-h] [-u URL] [-l LIST] [-d DOWNLOAD] [-o OUTPUT]
                    [-r RETIRE] [-t THREADS]
```

optional arguments:

  -h, --help            show this help message and exit
  
  -u URL, --url URL     Input a: URL
  
  -l LIST, --list LIST  Input a: URL list
  
  -d DOWNLOAD, --download DOWNLOAD
  
   Download javascript files (it is also possible to specify the download path)
                        
  -o OUTPUT, --output OUTPUT
  
   Save javascript links to file
                        
  -r RETIRE, --retire RETIRE
  
   Run RetireJS against downloaded javascripts (output file .json is required)
   
  -t THREADS, --threads THREADS
  
   Number of threads to use (default: 10)

  ------------------------------------------------------------------------
  
### Examples

* Collect links from a single URL (CLI output):

```bash
python jsCatcher.py -u https://www.example.com
```

* Collect links from a list of URL and save to file:

```bash
python jsCatcher.py -l url.txt -o jslinks.txt
```

* Collect javascript files from an url list and save them sorted by domain:

```bash
python jsCatcher.py -l url.txt -d test/
```

* Collect javascript files from an url list and save them sorted by domain then run Retire JS:

```bash
python jsCatcher.py -l url.list -d /url/ -r example.json
```

* Use multithreading with 20 threads for faster processing:

```bash
python jsCatcher.py -l url.list -d /url/ -t 20
```

### Additional Tools

You can also run LinkFinder (https://github.com/GerbenJavado/LinkFinder) to catch other links or endpoints in the JavaScript files.

------------------------------------------------------------------------

## Features

- Extract JavaScript links from a single URL or a list of URLs
- Download JavaScript files for offline analysis
- Save JavaScript links to a file
- Multithreaded processing for faster execution
- Integration with Retire.js for vulnerability scanning
- Auto-installation of required dependencies
- Python 2/3 compatibility

------------------------------------------------------------------------

If you earn some $$$ with my tool feel free to...

<a href="https://www.buymeacoffee.com/Locu" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/default-white.png" alt="Buy Me A Beer"></a>
