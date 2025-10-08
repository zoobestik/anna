import time
from os import makedirs
from os.path import join, dirname, exists
from re import sub
from typing import Set, List, Dict, Optional
from urllib.parse import urljoin

import requests
from lxml import html
from markitdown import MarkItDown

markitdown = MarkItDown()


class Scraper:
    def __init__(self, start_url: str, link_selector: str,
                 content_selectors: Dict[str, str], max_pages: int = 10):
        self.start_url = start_url
        self.link_selector = link_selector
        self.content_selectors = content_selectors
        self.max_pages = max_pages
        self.visited: Set[str] = set()
        self.results: List[Dict[str, str]] = []

    def _get_page(self, url: str) -> Optional[html.HtmlElement]:
        cache_dir = 'src/cache'
        cache_file = join(cache_dir, url.split('://')[-1])

        if exists(cache_file):
            with open(cache_file, 'r', encoding='utf-8') as f:
                return html.fromstring(f.read())

        makedirs(dirname(cache_file), exist_ok=True)

        try:
            response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
            response.raise_for_status()
            with open(cache_file, 'w', encoding='utf-8') as f:
                text = sub('charset=windows-1251', 'charset=utf-8', response.text )
                f.write(text)
            time.sleep(.5) # Be nice to servers
            return html.fromstring(response.content)
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None

    def _extract_links(self, tree: html.HtmlElement, base_url: str) -> Set[str]:
        links = set()
        for href in tree.xpath(self.link_selector):
            url = urljoin(base_url, href)
            links.add(url)
        return links

    def _scrape_content(self, tree: html.HtmlElement, url: str) -> Dict[str, str]:
        result = {'url': url}
        for key, selector in self.content_selectors.items():
            elements = tree.xpath(selector)
            text = ''

            if elements:
                node = elements[0]
                text = node if isinstance(node, str) else html.tostring(node, encoding='unicode').strip()
            result[key] = text
        return result

    def scrape(self):
        queue = [self.start_url]

        while queue and len(self.visited) < self.max_pages:
            current_url = queue.pop(0)
            if current_url in self.visited:
                continue

            print(f"Scraping: {current_url}")
            tree = self._get_page(current_url)
            if tree is not None:
                self.visited.add(current_url)
                self.results.append(self._scrape_content(tree, current_url))
                if current_url == self.start_url:
                    queue.extend(self._extract_links(tree, current_url) - self.visited)

        return self.results


if __name__ == "__main__":
    # Example configuration
    config = {
        'start_url': 'https://politkovskaya.novayagazeta.ru/pub/pub.shtml',
        # 'start_url': 'https://politkovskaya.novayagazeta.ru/pub/2003/2003-016.shtml',
        'link_selector': '//td[@width="468"]//a/@href',  # XPath for links
        'content_selectors': {
            'html': '//td[@width="468"]//td[1]',  # XPath for title
            'title': '//title/text()',
        },
        'max_pages': 1000
    }

    scraper = Scraper(**config)
    results = scraper.scrape()
    print(f"Scraped {len(results)} pages:")

    for result in results:
        url_path = result['url']
        html_content = result['html']
        title = sub('\n', ' ', result['title']).strip()

        local_filename = sub(r'\.shtml$', '.html', url_path.split('://')[-1])
        filename = join("src", "html", local_filename)
        makedirs(dirname(filename), exist_ok=True)

        print(f"Writing {filename}")
        with open(filename, 'w', encoding='utf-8') as f:
            content = html_content
            f.write(content)

        md_filename = join("src", "markdown", sub(r'\.html$', '.md', local_filename))
        makedirs(dirname(md_filename), exist_ok=True)
        with open(md_filename, 'w', encoding='utf-8') as f:
            document = markitdown.convert(filename)
            md = sub(r' {2}', '\n', document.markdown)
            md = sub(r'(\[[^]]*\]\((?!https?://)[^)]+)\.shtml\)', r'\1.md)', md)
            md = sub(r'   +', '\n', md)
            md = sub(r'\n\*\*— (.+)\*\*', r'\n— **\1**', md)
            md = sub(r'\n\*— (.+)\*', r'\n— **\1**', md)
            md = sub(r'\n ?•', '\n -', md)
            md = sub(r'\n +\n', '\n\n', md)
            md = sub(r'\n\*\*((«|\.\.\.)?([А-Яа-я]|[0-9]+))\*\*', r'\n\1', md)
            for i in range(0, 2):
                md = sub(r'(\n *— [^\n]+)\n(\n *— )', r'\1\2', md)
                md = sub(r'(\n *- [^\n]+)\n(\n *- )', r'\1\2', md)
            md = sub(r'\.\.\.', '…', md)
            md = sub(r'(!\[[^]]*\]\()([^)]+\.(jpg|gif|png)\))', fr'\1https://{dirname(local_filename)}/\2', md)
            md = sub(r'\*\*(\d+ ГОД)\*\*', r'\n# \1', md)

            md = '# ' + title + '\n\n ' + md
            md = sub(f'\n *\*\* *{title} *\*\* *\n', '\n', md)
            md = sub(r'\n\n\n+', '\n\n', md)
            f.write(md)
