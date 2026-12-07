import unittest,json,io
from unittest.mock import Mock
from PIL import Image
from src.quizzes import generate_quiz
from src.vision import interpret_image
from src.llm import ProviderError

class AdvancedTests(unittest.TestCase):
    def test_quiz_validation(self):
        chunks=[{"text":"The laboratory uses 37 sensors.","source":"x.pdf","page":1}]
        good={"question":"How many?","options":["37","3","7","0"],"correct":0,"source_id":0,"quote":"37 sensors"}
        self.assertEqual(generate_quiz(chunks,lambda _:json.dumps([good]))[0]["page"],1)
        for change in [{"source_id":True},{"source_id":9},{"correct":4},{"options":["a"]*4},{"quote":"invented"}]:
            with self.subTest(change=change),self.assertRaises(ValueError):
                generate_quiz(chunks,lambda _:json.dumps([dict(good,**change)]))
        for raw in ["oops","null","{}","[]"]:
            with self.assertRaises(ValueError):generate_quiz(chunks,lambda _:raw)
    def test_vision_wire_format(self):
        out=io.BytesIO();Image.new("RGB",(30,30),"red").save(out,format="PNG")
        for name,kind in [("Anthropic (Claude)","image"),("OpenAI (GPT)","image_url")]:
            c=Mock(provider=name);c.chat.return_value="Red square"
            self.assertEqual(interpret_image(out.getvalue(),"Describe",c),"Red square")
            self.assertEqual(c.chat.call_args.args[0][1]["content"][1]["type"],kind)
        with self.assertRaises(ProviderError):interpret_image(out.getvalue(),"Describe",Mock(provider="Groq"))
