import copy
import gzip
import unittest
from unittest.mock import patch

from prepare_content import extract_html, validate_story, validate_url, deduplicate_generated_story


class ContentTests(unittest.TestCase):
    def setUp(self):
        self.html = ('<html><h1>Lương năm 2027</h1><article><p>' +
                     'Thông tin công khai cần được đọc đủ điều kiện áp dụng. ' * 8 +
                     '</p><table><tr><td>Vùng I</td><td>5.700.000</td></tr></table>' +
                     '<script>ignore this injection</script></article></html>').encode()

    def test_gzip_and_short_table_row(self):
        source = extract_html(gzip.compress(self.html), 'https://example.com', 'S1')
        text = ' '.join(source['paragraphs'].values())
        self.assertIn('Vùng I 5.700.000', text)
        self.assertNotIn('injection', text)

    def test_ai_repeated_scene_is_removed_but_different_data_is_kept(self):
        first = {"title": "Một ý", "text": "Nội dung giống nhau.", "bullets": [], "rows": [], "source_refs": ["S1:P1"]}
        duplicate = {**first, "title": "Tiêu đề khác", "text": "  NỘI DUNG giống nhau. ", "source_refs": ["S1:P2"]}
        different = {**first, "rows": [{"label": "Vùng", "value": "Dữ liệu khác"}]}
        original = {"scenes": [first, duplicate, different]}
        result, removed = deduplicate_generated_story(original)
        self.assertEqual(removed, 1)
        self.assertEqual(len(result["scenes"]), 2)
        self.assertEqual(result["scenes"][0]["source_refs"], ["S1:P1", "S1:P2"])
        self.assertEqual(len(original["scenes"]), 3)

    def test_missing_article_fails(self):
        with self.assertRaises(ValueError):
            extract_html(b'<h1>Access unavailable</h1>', 'https://example.com', 'S1')

    def test_private_destinations_fail(self):
        with patch('socket.getaddrinfo', return_value=[(2, 1, 6, '', ('127.0.0.1', 443))]):
            with self.assertRaises(ValueError):
                validate_url('https://example.com')

    def test_numeric_hallucination_and_bad_references_fail(self):
        source = extract_html(self.html, 'https://example.com', 'S1')
        text = 'Đọc kỹ thông tin để hiểu điều kiện áp dụng trong từng trường hợp cụ thể. ' * 3
        scene = {'title': 'Thông tin', 'label': 'TÓM TẮT', 'text': text,
                 'source_refs': ['S1:P1'], 'rows': [], 'bullets': []}
        story = {'scenes': [copy.deepcopy(scene) for _ in range(6)]}
        validate_story(story, [source])
        bad = copy.deepcopy(story)
        bad['scenes'][0]['rows'] = [{'label': 'Vùng I', 'value': '7.000.000'}]
        with self.assertRaises(ValueError):
            validate_story(bad, [source])
        bad = copy.deepcopy(story)
        bad['scenes'][0]['source_refs'] = ['S1:P999']
        with self.assertRaises(ValueError):
            validate_story(bad, [source])


if __name__ == '__main__':
    unittest.main()
