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

    def test_pc_cost_benefit_upgrade_topic(self):
        answer = assistant.offline_answer("Qual upgrade tem melhor custo-benefício para meu PC?")
        self.assertIn("orçamento", answer.lower())
        self.assertIn("compatibilidade", answer.lower())
        self.assertIn("preços", answer.lower())

    def test_pc_component_compatibility_topic(self):
        answer = assistant.offline_answer("Minha placa-mãe DDR4 é compatível com uma memória DDR5?")
        self.assertIn("DDR4", answer)
        self.assertIn("DDR5", answer)
        self.assertIn("placa-mãe", answer)

    def test_energy_cost_calculation(self):
        answer = assistant.offline_answer("Meu PC consome 300W por 5h/dia, 30 dias, tarifa R$ 0,90/kWh")
        self.assertIn("45.00 kWh", answer)
        self.assertIn("R$ 40.50", answer)

    def test_energy_cost_explains_missing_data(self):
        answer = assistant.offline_answer("Como calculo o gasto de energia do PC?")
        self.assertIn("R$/kWh", answer)

    def test_general_pc_prompt_and_price_caution(self):
        self.assertIn("assistente geral de informática", assistant.SYSTEM_PROMPT.lower())
        self.assertIn("preços", assistant.SYSTEM_PROMPT.lower())
        answer = assistant.offline_answer("Quanto custa uma placa de vídeo hoje?")
        self.assertIn("preços", answer.lower())
        self.assertIn("tempo real", answer.lower())

    def test_help_page_covers_general_pc_topics(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        for phrase in ("CPU • GPU • RAM", "Upgrade custo-benefício", "Compatibilidade",
                       "Custo de energia", "IA generativa local (Ollama)",
                       "Pergunte sobre PC, peças, compatibilidade"):
            self.assertIn(phrase, source)

    def test_game_search_has_dynamic_filters_and_persistent_favorites(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        for phrase in ("Todos os jogos", "Em execução", "Perfil dedicado", "Emuladores",
                       "Favoritos", "def toggle_game_favorite(s):", "'favorite_games'",
                       "s.q.setClearButtonEnabled(True)", "BUSCA RÁPIDA",
                       "def search(s, text):"):
            self.assertIn(phrase, source)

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

    def test_application_has_pc_market_navigation_and_price_comparison(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        self.assertIn("add('◈', 'ZN PC Market AI', lambda: s.go(8), 8)", source)
        self.assertIn("s.p_perf, s.p_market", source)
        self.assertIn("def search_market_prices(s):", source)
        self.assertIn("def send_market_question(s, question=None):", source)
        self.assertIn("market_cheapest", source)
        self.assertIn("market_highest", source)
        self.assertIn("store_api_key", source)
        self.assertIn("QDesktopServices.openUrl", source)

    def test_pc_market_has_online_huggingchat_mode(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        self.assertIn("IA online (HuggingChat)", source)
        self.assertIn("def market_ai_mode_changed(s, index):", source)
        self.assertIn("def open_market_online(s, question=None):", source)
        self.assertIn("https://huggingface.co/chat/", source)
        self.assertIn("QApplication.clipboard().setText(q)", source)
        self.assertIn("if selected_mode == 2:", source)
        self.assertIn("resposta permanece no site", source)

    def test_dashboard_matches_reference_layout_with_live_metrics(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        for phrase in (
            "class Hero(QWidget):", "class Gauge(QWidget):", "class Tile(QWidget):", "class Bars(QWidget):",
            "s.dash_hero = Hero()", "s.dash_health = Gauge(", "s.dash_cpu = Tile('CPU'",
            "s.dash_gpu = Tile('GPU'", "s.dash_ram = Tile('RAM'", "s.dash_disk = Tile('Disco (C:)'",
            "s.dash_bars = Bars()", "SEUS JOGOS FAVORITOS", "OTIMIZAR MEU PC", "GAME BOOSTER",
            "PC classe", "Sensor indisponível", "ZN Optimizer v{updater.APP_VERSION}",
            "add('⌂', 'Dashboard', lambda: s.go(0), 0)",
            "add('📊', 'Hardware Monitor', lambda: s.go(7), 7)",
        ):
            self.assertIn(phrase, source)
        self.assertIn("ZN</span>", source)
        self.assertIn("s.dash_network.set('Conectado'", source)
        self.assertIn("s.dash_temp_files.set(fmt(s.tmp)", source)

    def test_application_has_help_navigation_and_page(self):
        with open(os.path.join(ROOT, 'main.py'), encoding='utf-8') as f:
            source = f.read()
        self.assertIn("add('✦', 'Central de Ajuda IA', lambda: s.go(5), 5)", source)
        self.assertIn('def p_help(s):', source)
        self.assertIn('def send_help(s, question=None, test=False):', source)
        self.assertIn('Testar Ollama', source)


if __name__ == '__main__':
    unittest.main(verbosity=2)
