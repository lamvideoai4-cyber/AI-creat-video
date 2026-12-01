import copy
import gzip
import unittest
from unittest.mock import patch

from prepare_content import extract_html, validate_story, validate_url, deduplicate_generated_story, generate_validated, numeric_values, resolve_template, TEMPLATES, generate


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

    def test_template_routing_and_role_counts(self):
        self.assertEqual(resolve_template('auto', 'https://github.com/Cuongyd196/cit-voice-studio'), 'repo')
        self.assertEqual(resolve_template('auto', 'https://example.com/story'), 'article')
        self.assertEqual(resolve_template('auto', ''), 'article')
        self.assertEqual(resolve_template('article', 'https://github.com/Cuongyd196/cit-voice-studio'), 'article')
        self.assertEqual(len(TEMPLATES['repo']['roles']), 7)
        self.assertEqual(len(TEMPLATES['article']['roles']), 6)
        with self.assertRaises(ValueError):
            resolve_template('repo', 'https://example.com/story')
        with self.assertRaises(ValueError):
            resolve_template('untrusted', '')

    def test_gemini_citations_are_constrained_to_real_source_ids(self):
        import tempfile
        from pathlib import Path
        for refs in ({'S1:P1': 'Nội dung văn bản đã dán.'},
                     {'S1:P1': 'Đoạn mở đầu.', 'S1:P2': 'Đoạn tiếp theo.'}):
            sources = [{'id': 'S1', 'title': 'Bản thử', 'host': 'Văn bản', 'paragraphs': refs}]
            with tempfile.TemporaryDirectory() as directory, \
                 patch('prepare_content.OUT', Path(directory)), \
                 patch('prepare_content.generate_gemini', return_value=({'scenes': []}, 0, 'test', {})) as call:
                generate(sources, 'gemini')
            field = call.call_args.args[2]['properties']['scenes']['items']['properties']['source_refs']
            self.assertEqual(field['minItems'], 1)
            self.assertEqual(field['items']['enum'], list(refs))
            self.assertNotIn('S1:P23', field['items']['enum'])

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

    def test_gemini_rewrites_overlong_draft_and_counts_all_usage(self):
        source = extract_html(self.html, 'https://example.com', 'S1')
        def draft(words):
            return {'scenes': [{'title': 'Thông tin', 'label': 'TÓM TẮT',
                'text': letter + ' ' + 'nội dung ' * words,
                'source_refs': ['S1:P1'], 'rows': [], 'bullets': []}
                for letter in 'abcdef']}
        with patch('prepare_content.generate', side_effect=[
                (draft(31), 4.0, 'gemini-test', {'totalTokenCount': 100}),
                (draft(20), 3.0, 'gemini-test', {'totalTokenCount': 80})]) as generate:
            story, seconds, model, usage, removed, rewrites = generate_validated([source], 'gemini')
        self.assertEqual(generate.call_count, 2)
        self.assertIn('378', generate.call_args_list[1].args[2])
        self.assertEqual(seconds, 7)
        self.assertEqual(usage['totalTokenCount'], 180)
        self.assertEqual(rewrites, 1)
        validate_story(story, [source])

    def test_dates_allow_verbalized_day_and_month_without_accepting_unseen_numbers(self):
        available = numeric_values('Hà Nội, ngày 1/12; hiệu lực 01/12/2026.')
        self.assertFalse(numeric_values('ngày 1 tháng 12 năm 2026') - available)
        self.assertEqual(numeric_values('ngày 2 tháng 12') - available, {'2'})
        self.assertNotIn('12', numeric_values('lãi suất 1.12%'))

    def test_explicit_vietnamese_counts_match_digits_but_year_word_is_not_five(self):
        self.assertFalse(numeric_values('5 nhóm, 4 trụ cột') - numeric_values('năm nhóm, bốn trụ cột', include_written=True))
        self.assertNotIn('5', numeric_values('Trong năm 2026', include_written=True))

    def test_gemini_invalid_rewrite_still_fails_and_api_errors_are_not_replayed(self):
        source = extract_html(self.html, 'https://example.com', 'S1')
        bad = {'scenes': []}
        with patch('prepare_content.generate', return_value=(bad, 1, 'gemini-test', {})) as generate:
            with self.assertRaises(ValueError):
                generate_validated([source], 'gemini')
            self.assertEqual(generate.call_count, 2)
        with patch('prepare_content.generate', side_effect=RuntimeError('quota')) as generate:
            with self.assertRaises(RuntimeError):
                generate_validated([source], 'gemini')
            self.assertEqual(generate.call_count, 1)


if __name__ == '__main__':
    unittest.main()
