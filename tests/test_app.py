import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import httpx
from fastapi.testclient import TestClient
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from openai import APITimeoutError
from streamlit.testing.v1 import AppTest

from backend import ai_agent, main, tools


class ToolCallingModel(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(main.app)

    def test_health_and_missing_configuration(self):
        with patch.object(main, "OPENAI_API_KEY", ""):
            self.assertEqual(self.client.get("/health").json(), {"status": "ok", "chat_configured": False})
            self.assertEqual(self.client.post("/ask", json={"message": "Hello"}).status_code, 503)

    def test_invalid_chat_input(self):
        for body in (
            {"message": "   "},
            {"message": "x" * 4001},
            {"message": "Hello", "history": [{"role": "system", "content": "Invalid role"}]},
        ):
            with self.subTest(body=body):
                self.assertEqual(self.client.post("/ask", json=body).status_code, 422)

    def test_graph_runs_therapist_search_and_returns_final_text(self):
        model = ToolCallingModel(responses=[
            AIMessage(content="", tool_calls=[{
                "name": "find_nearby_therapists_by_location",
                "args": {"location": "Pune"},
                "id": "search",
            }]),
            AIMessage(content="Here are the results."),
        ])
        ai_agent.get_graph.cache_clear()
        self.addCleanup(ai_agent.get_graph.cache_clear)

        with (
            patch.object(main, "OPENAI_API_KEY", "test"),
            patch.object(ai_agent, "ChatOpenAI", return_value=model),
            patch.object(ai_agent, "find_nearby_therapists", return_value="A directory") as search,
            patch.object(main, "call_emergency") as call,
        ):
            result = self.client.post("/ask", json={
                "message": "Please look there.",
                "history": [{"role": "user", "content": "I live in Pune."}],
            })
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json(), {
            "response": "Here are the results.",
            "tool_called": "find_nearby_therapists_by_location",
        })
        search.assert_called_once_with("Pune")
        call.assert_not_called()

    def test_provider_error_has_safe_response(self):
        graph = Mock()
        graph.invoke.side_effect = APITimeoutError(request=httpx.Request("POST", "https://example.com"))
        with patch.object(main, "OPENAI_API_KEY", "test"), patch.object(main, "get_graph", return_value=graph):
            self.assertEqual(self.client.post("/ask", json={"message": "Hello"}).status_code, 502)

    def test_call_requires_token_and_throttles_repeats(self):
        with (
            patch.object(main, "EMERGENCY_CONTACT", "@test"),
            patch.object(main, "EMERGENCY_CALL_TOKEN", "test-token"),
            patch.object(main, "_next_call_at", 0),
            patch.object(main, "call_emergency", return_value=True) as call,
        ):
            self.assertEqual(self.client.post("/emergency-call").status_code, 403)
            headers = {"Call-Token": "test-token"}
            approved = self.client.post("/emergency-call", headers=headers)
            self.assertEqual(approved.status_code, 200)
            self.assertIn("unconfirmed", approved.json()["response"])
            self.assertEqual(self.client.post("/emergency-call", headers=headers).status_code, 429)
        call.assert_called_once_with()


class ToolTests(unittest.TestCase):
    def test_search_handles_blank_location_and_malformed_results(self):
        response = Mock()
        response.json.return_value = {"results": [None, {"title": "Directory", "url": "https://example.com"}]}
        with patch.object(tools, "TAVILY_API_KEY", "test"), patch.object(tools.requests, "post", return_value=response) as post:
            self.assertIn("city", tools.find_nearby_therapists(" "))
            post.assert_not_called()
            self.assertEqual(tools.find_nearby_therapists("Pune"), "- Directory (https://example.com)")

    def test_ollama_timeout_falls_back(self):
        with patch.object(tools.ollama_client, "chat", side_effect=httpx.ReadTimeout("test")):
            self.assertIn("unavailable", tools.query_medgemma("Hello"))


class FrontendTests(unittest.TestCase):
    def test_chat_sends_recent_history_and_clears_it(self):
        path = Path(__file__).resolve().parents[1] / "streamlit_app.py"
        app = AppTest.from_file(str(path)).run()
        response = Mock(ok=True)
        response.json.return_value = {"response": "I hear you.", "tool_called": "None"}
        with patch("requests.post", return_value=response) as post:
            app.chat_input[0].set_value("Hello").run()
            app.chat_input[0].set_value("More detail").run()
        self.assertEqual(post.call_args.kwargs["json"]["history"], [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "I hear you."},
        ])
        app.button[0].click().run()
        self.assertEqual(len(app.chat_message), 0)
        self.assertFalse(app.exception)
