import unittest
from unittest.mock import patch, Mock
from streamlit.testing.v1 import AppTest
from src.providers import PROVIDERS
from src.llm import Connection, ProviderError
from src.rag_agent import answer_question

class PersonalKeys(unittest.TestCase):
    def test_each_provider_uses_only_its_key(self):
        with patch("src.llm.requests.post") as post:
            for provider,spec in PROVIDERS.items():
                with self.subTest(provider=provider):
                    conn=Connection(provider,spec.model,"demo-secret")
                    native=provider=="Anthropic (Claude)"
                    post.return_value=Mock(status_code=200)
                    post.return_value.json.return_value={"content":[{"type":"text","text":"OK"}]} if native else {"choices":[{"message":{"content":"OK"}}]}
                    self.assertEqual(conn.chat([{"role":"system","content":"Rules"},{"role":"user","content":"Hello"}]),"OK")
                    args,kwargs=post.call_args
                    self.assertEqual(args,(spec.endpoint,))
                    self.assertFalse(kwargs["allow_redirects"])
                    self.assertEqual(kwargs["headers"].get("x-api-key") if native else kwargs["headers"]["Authorization"],"demo-secret" if native else "Bearer demo-secret")
                    self.assertEqual(kwargs["json"]["model"],spec.model)
                    if native: self.assertEqual(kwargs["json"]["system"],"Rules")
                    self.assertNotIn("demo-secret",repr(conn))

    def test_provider_error_never_echoes_body(self):
        with patch("src.llm.requests.post",return_value=Mock(status_code=401,text="fake-secret")):
            with self.assertRaises(ProviderError) as e:
                Connection("Groq","test","fake-secret").chat([])
            self.assertNotIn("fake-secret",str(e.exception))

    def test_entire_pipeline_uses_supplied_client(self):
        results=[dict(text=str(i),page=i,source="x") for i in [1,2]]
        personal=Mock(side_effect=["rewrite","followup","answer [1]",'{"supported":true}'])
        with patch("src.rag_agent.chat",side_effect=AssertionError("host fallback")),patch("src.rag_agent.hybrid_search",return_value=results):
            self.assertEqual(answer_question("What is the value?",results,chat_fn=personal)["answer"],"answer [1]")
        self.assertEqual(personal.call_count,4)

    def test_two_sessions_replacement_failure_and_disconnect(self):
        with patch("streamlit.page_link"),patch.object(Connection,"chat",return_value="OK") as chat:
            a=AppTest.from_file("pages/1_Add_API_key.py").run()
            b=AppTest.from_file("pages/1_Add_API_key.py").run()
            self.assertFalse(a.exception)
            self.assertEqual(len(a.selectbox[0].options),6)
            for session,provider,key in [(a,"Groq","fake-A"),(b,"Anthropic (Claude)","fake-B")]:
                session.selectbox[0].set_value(provider).run()
                session.text_input[1].set_value(key)
                session.button[-1].click().run()
                self.assertFalse(session.exception)
                self.assertEqual(session.session_state.personal_connection.key,key)
            chat.side_effect=ProviderError("Not authorized")
            a.text_input[1].set_value("bad")
            a.button[-1].click().run()
            self.assertEqual(a.session_state.personal_connection.key,"fake-A")
            self.assertTrue(a.error)
            a.button[0].click().run()
            self.assertNotIn("personal_connection",a.session_state)
            self.assertEqual(b.session_state.personal_connection.key,"fake-B")
