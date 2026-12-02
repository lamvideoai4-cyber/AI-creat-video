import tempfile
import unittest
from pathlib import Path
from source_images import candidate, html_images, markdown_images, attach_images
from bs4 import BeautifulSoup


class SourceImageTests(unittest.TestCase):
    def test_article_images_exclude_sidebar_small_and_unsafe_assets(self):
        soup = BeautifulSoup('''<meta property="og:image" content="/cover.jpg"><article>
          <img src="/photo.png" alt="A demonstration"><p>Relevant description of the image.</p>
          <aside><img src="/advert.jpg"></aside><img width="32" src="/logo.png">
          <img src="data:image/png,abc"><img src="https://img.shields.io/badge/a">
          </article>''', 'html.parser')
        images = html_images(soup, soup.article, 'https://example.com/story')
        self.assertEqual([i['url'] for i in images], ['https://example.com/photo.png', 'https://example.com/cover.jpg'])
        self.assertIn('Relevant description', images[0]['paragraph'])

    def test_readme_relative_images_and_github_blob_links(self):
        images = markdown_images('![UI](./docs/ui.png)\n<img src="https://github.com/a/b/blob/main/demo.jpg">',
                                 'https://raw.githubusercontent.com/a/b/main/README.md')
        self.assertEqual([i['url'] for i in images], ['https://raw.githubusercontent.com/a/b/main/docs/ui.png',
                                                    'https://raw.githubusercontent.com/a/b/main/demo.jpg'])
        self.assertIsNone(candidate('http://example.com/a.png', 'https://example.com'))
        self.assertIsNone(candidate('https://user:pass@example.com/a.png', 'https://example.com'))

    def test_failed_and_duplicate_images_fall_back_without_cross_source_attribution(self):
        sources = [{'id':'S1','url':'https://example.com/story','images':[
            {'url':'https://example.com/bad.jpg'}, {'url':'https://example.com/good.jpg','caption':'robot'},
            {'url':'https://example.com/duplicate.jpg'}]}]
        story = {'scenes':[{'title':'robot','source_refs':['S1:P1'],'image':{'path':'/etc/passwd'}},
                           {'title':'Other','source_refs':['S2:P1']}]}
        def downloader(url, destination):
            if 'bad' in url: raise OSError('unavailable')
            destination.write_bytes(b'JPEG fixture')
            return 'same-digest'
        with tempfile.TemporaryDirectory() as directory:
            metrics = attach_images(story,sources,directory,downloader)
            self.assertEqual(metrics['downloaded'],1)
            self.assertEqual(story['scenes'][0]['image']['sourceId'],'S1')
            self.assertNotIn('image',story['scenes'][1])
            self.assertEqual(len(list((Path(directory)/'images').glob('*.jpg'))),1)
        no_images={'scenes':[{'source_refs':['S1:P1'],'image':{'path':'untrusted'}}]}
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(attach_images(no_images,[],directory)['illustrated_scenes'],0)
            self.assertNotIn('image',no_images['scenes'][0])

    def test_local_files_and_private_network_cannot_be_downloaded(self):
        from source_images import download_image
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory:
            target=Path(directory)/'asset.jpg'
            with self.assertRaises(ValueError): download_image('file:///etc/passwd',target)
            with patch('socket.getaddrinfo',return_value=[(2,1,6,'',('127.0.0.1',443))]):
                with self.assertRaises(ValueError): download_image('https://example.com/image.jpg',target)
            self.assertFalse(target.exists())

if __name__ == '__main__': unittest.main()
