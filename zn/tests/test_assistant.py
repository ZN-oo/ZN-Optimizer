import json
import os
import sys
import unittest
from unittest.mock import patch, MagicMock

ROOT = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, ROOT)
from core import assistant


class AssistantTests(unittest.TestCase):
    def test_known_help_topics(self):
        topics = [
            ('meu PC está lento', 'investigar lentidão'),
            ('como vejo a memória RAM?', 'RAM'),
            ('quero otimizar FiveM', 'FiveM'),
            ('free fire no LDPlayer', 'emulador'),
            ('como limpar arquivos temporários?', 'Limpeza'),
            ('meu papel de parede não aparece', 'fundo do app'),
            ('meu ping está alto', 'latência'),
            ('como atualizar drivers NVIDIA?', 'fabricante'),
            ('como desfazer uma mudança?', 'restauração'),
        ]
        for question, expected in topics:
            with self.subTest(question=question):
                answer = assistant.offline_answer(question)
                self.assertIn(expected.lower(), answer.lower())

    def test_unknown_topic_is_honest(self):
        answer = assistant.offline_answer('pergunta muito específica e desconhecida')
        self.assertIn('não encontrei', answer.lower())

    def test_blank_question(self):
        self.assertIn('digite', assistant.offline_answer('').lower())

    def test_external_ollama_host_blocked(self):
        with self.assertRaises(ValueError):
            assistant.ollama_answer('oi', endpoint='https://example.com/api/chat')

    def test_ollama_embedded_credentials_cannot_bypass_localhost_check(self):
        malicious = 'http://127.0.0.1:password@evil.example:11434/api/chat'
        with self.assertRaises(ValueError):
            assistant.ollama_answer('oi', endpoint=malicious)

    def test_ollama_local_response(self):
        fake = MagicMock()
        fake.__enter__.return_value.read.return_value = json.dumps(
            {'message': {'content': 'Conexão local funcionando'}}
        ).encode('utf-8')
        mocked = MagicMock(return_value=fake)
        history = [{'role': 'user', 'content': 'meu PC está lento'}, {'role': 'assistant', 'content': 'vamos verificar a RAM'}]
        with patch('urllib.request.urlopen', mocked):
            answer = assistant.ollama_answer('qual o próximo passo?', endpoint='http://127.0.0.1:11434/api/chat', history=history)
        self.assertEqual(answer, 'Conexão local funcionando')
        request = mocked.call_args.args[0]
        payload = json.loads(request.data.decode('utf-8'))
        self.assertEqual(payload['messages'][-3]['content'], history[0]['content'])
        self.assertEqual(payload['messages'][-2]['content'], history[1]['content'])
        self.assertEqual(payload['messages'][-1]['content'], 'qual o próximo passo?')

    def test_ask_offline_mode(self):
        result = assistant.ask('como otimizar FiveM?')
        self.assertEqual(result['mode'], 'Ajuda integrada (offline)')
        self.assertIn('FiveM', result['answer'])

    def test_application_has_help_navigation_and_page(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        self.assertIn("add('✦', 'Central de Ajuda IA', lambda: s.go(5), 5)", source)
        self.assertIn('def p_help(s):', source)
        self.assertIn('def send_help(s, question=None, test=False):', source)
        self.assertIn('Testar Ollama', source)


if __name__ == '__main__':
    unittest.main(verbosity=2)
