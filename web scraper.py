#beautiful soup reads HTML, and organizes it amongst other things
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from html.parser import HTMLParser
from urllib.parse import urljoin, urrlparse #imports urlib to make relative URL's, full

VIDEO_EXTENSIONS = (".mp4", ".webm", ".mov", ".mkv")

class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.video_sources = []  #src values from <video> and <source> tags

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            for name, value in attrs:
                if name.lower() == "href" and value:
                    self.links.append(value)

        #<video src="..."> and <source src="..."> hold video files
        elif tag.lower() in ("video", "source"):
            for name, value in attrs:
                if name.lower() == "src" and value:
                    self.video_sources.append(value)

#asks the user for a url instead of hardcoding it
def get_url_from_user():
    url = input("Enter a page URL : ").strip()
    if url == "":
        url = "https://github.com/jojosrepositories"  # original url as the default
        print("Nothing entered, using " + url)

    if not url.startswith("http"):
        url = "https://" + url  # lets the user type just "example.com"

    return url

#collects every video url on the page as a full url, no repeats
def find_video_urls(parser, base_url):
    video_urls = []

    # <video> and <source> tags
    for src in parser.video_sources:
        video_urls.append(urljoin(base_url, src))

    # regular links that end in a video file extension
    for href in parser.links:
        full_url = urljoin(base_url, href)
        path = urlparse(full_url).path.lower()  # path ignores any ?query part
        if path.endswith(VIDEO_EXTENSIONS):
            video_urls.append(full_url)

    # remove duplicates but keep the order
    unique_urls = []
    for video_url in video_urls:
        if video_url not in unique_urls:
            unique_urls.append(video_url)

    return unique_urls

#downloads one video into a folder, returns True if it worked
def download_video(video_url, folder="videos"):
    os.makedirs(folder, exist_ok=True)  # makes the folder if it isn't there

    file_name = os.path.basename(urlparse(video_url).path)
    if file_name == "":
        file_name = "video.mp4"
    file_path = os.path.join(folder, file_name)

    try:
        request = Request(video_url, headers={"User-Agent": "Mozilla/5.0"})
        response = urlopen(request, timeout=30)

        # reads and writes 1 MB at a time so big videos don't fill up memory
        with open(file_path, "wb") as video_file:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                video_file.write(chunk)

        print("Saved: " + file_path)
        return True

    except (HTTPError, URLError) as error:
        print("Failed to download " + video_url + ": " + str(error))
        return False

response = requests.get(url)

try:
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    response = urlopen(request, timeout=30)
    if response.status_code == 200:
        parser = LinkParser()
        parser.feed(response.read().decode("utf-8", errors="replace"))
    
        full_urls = []
        page_jumps = []
        relative_urls = []

        for href in parser.links:
            # Page-jump links
                if href.startswith("#"):
                    page_jumps.append(href)

            # Full URLs
                elif href.startswith("http"):
                    full_urls.append(href)

            # Relative URLs
                else:
                    full_url = urljoin(url, href)
                    relative_urls.append(full_url)

        print("FULL URLS:")
        print("\n".join(full_urls)) # .join "joins" all items into one string

        print("\nPAGE-JUMP LINKS:")
        print("\n".join(page_jumps))

        print("\nRELATIVE → FULL URLS:")
        print("\n".join(relative_urls))

        video_urls = find_video_urls(parser, url)
        print("\nVIDEOS FOUND:")
        if len(video_urls) == 0:
            print("None")
        else:
            for video_url in video_urls:
                print(video_url)

        answer = input("\nDownload these " + str(len(video_urls)) + " video(s)? (y/n): ").strip().lower()
            if answer == "y":
                saved = 0
                for video_url in video_urls:
                    if download_video(video_url):
                        saved += 1
                print("\nSaved " + str(saved) + " of " + str(len(video_urls)) + " videos to the 'videos' folder.")


    else:
        print("Failed to retrieve page")
except (HTTPError, URLError) as error:
    print(f"Failed to retrieve page: {error}")
