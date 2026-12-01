import io
import json
import unittest
import urllib.error
from unittest.mock import patch

from gemini_content import generate_gemini, parse_response, resolve_provider, GeminiError


def response(story=None, finish='STOP'):
    story = story or {'scenes': [{'title': 'Bản thử', 'text': 'Nội dung thử'}]}
    return {'candidates': [{'finishReason': finish, 'content': {'parts': [
        {'thought': True, 'text': 'Không phải JSON đầu ra'}, {'text': json.dumps(story)}]}}],
        'usageMetadata': {'promptTokenCount': 120, 'totalTokenCount': 180, 'unknown': 'not exported'}}


class GeminiTests(unittest.TestCase):
    def test_provider_selection_and_explicit_choice(self):
        self.assertEqual(resolve_provider({}), 'qwen')
        self.assertEqual(resolve_provider({'GEMINI_API_KEY': 'test-key'}), 'gemini')
        self.assertEqual(resolve_provider({'SCRIPT_PROVIDER': 'qwen', 'GEMINI_API_KEY': 'test'}), 'qwen')
        with self.assertRaises(GeminiError):
            resolve_provider({'SCRIPT_PROVIDER': 'other'})

    def test_missing_key_or_bad_model_never_sends_request(self):
        with patch('gemini_content.urllib.request.urlopen') as send:
            with self.assertRaises(GeminiError):
                generate_gemini('rules', 'source', {}, {})
            with self.assertRaises(GeminiError):
                generate_gemini('rules', 'source', {}, {'GEMINI_API_KEY': 'test', 'GEMINI_MODEL': 'https://elsewhere'})
            send.assert_not_called()

    def test_structured_request_key_only_in_header(self):
        env = {'GEMINI_API_KEY': 'secret-fixture-key'}
        with patch('gemini_content.urllib.request.urlopen', return_value=io.BytesIO(json.dumps(response()).encode())) as send:
            story, elapsed, model, usage = generate_gemini('rules /no_think', 'source data', {'type': 'object'}, env)
        request = send.call_args.args[0]
        self.assertNotIn(env['GEMINI_API_KEY'], request.full_url)
        self.assertNotIn(env['GEMINI_API_KEY'].encode(), request.data)
        self.assertEqual(request.get_header('X-goog-api-key'), env['GEMINI_API_KEY'])
        body = json.loads(request.data)
        self.assertEqual(body['generationConfig']['responseMimeType'], 'application/json')
        self.assertEqual(body['generationConfig']['responseJsonSchema'], {'type': 'object'})
        self.assertNotIn('tools', body)
        self.assertEqual(len(story['scenes']), 1)
        self.assertEqual(model, 'gemini-3.1-flash-lite')
        self.assertEqual(usage, {'promptTokenCount': 120, 'totalTokenCount': 180})

    def test_incomplete_blocked_and_non_json_results_are_rejected(self):
        for data in (response(finish='MAX_TOKENS'), {'promptFeedback': {'blockReason': 'SAFETY'}},
                     {'candidates': []}, [], {'candidates': [{'finishReason': 'STOP', 'content': {'parts': [{'text': 'bad json'}]}}]}):
            with self.subTest(data=data):
                with self.assertRaises(GeminiError):
                    parse_response(data)

    def test_short_rate_limit_retries_once_without_fallback(self):
        error = urllib.error.HTTPError('https://api.test', 429, 'limited', {'Retry-After': '0'}, io.BytesIO(b'{}'))
        good = io.BytesIO(json.dumps(response()).encode())
        with patch('gemini_content.urllib.request.urlopen', side_effect=[error, good]) as send, patch('gemini_content.time.sleep') as sleep:
            generate_gemini('rules', 'source', {}, {'GEMINI_API_KEY': 'test'})
        self.assertEqual(send.call_count, 2)
        sleep.assert_called_once_with(0)

    def test_daily_quota_stops_and_does_not_expose_provider_body(self):
        error = urllib.error.HTTPError('https://api.test', 429, 'limited', {}, io.BytesIO(b'{"quotaId":"RequestsPerDay", "secret":"hidden-body"}'))
        with patch('gemini_content.urllib.request.urlopen', side_effect=error) as send:
            with self.assertRaises(GeminiError) as caught:
                generate_gemini('rules', 'source', {}, {'GEMINI_API_KEY': 'test'})
        self.assertEqual(send.call_count, 1)
        self.assertNotIn('hidden-body', str(caught.exception))
        self.assertIn('hạn mức', str(caught.exception))

    def test_uncertain_timeout_is_not_replayed(self):
        with patch('gemini_content.urllib.request.urlopen', side_effect=TimeoutError('private details')) as send:
            with self.assertRaises(GeminiError) as caught:
                generate_gemini('rules', 'source', {}, {'GEMINI_API_KEY': 'test'})
        self.assertEqual(send.call_count, 1)
        self.assertNotIn('private details', str(caught.exception))


if __name__ == '__main__':
    unittest.main()
