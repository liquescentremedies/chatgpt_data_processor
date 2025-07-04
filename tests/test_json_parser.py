from core.json_parser import ChatGPTJSONParser


def test_timestamp_to_iso():
    parser = ChatGPTJSONParser()
    assert parser._timestamp_to_iso(0) is None


def test_get_message_content():
    parser = ChatGPTJSONParser()
    msg = {'content': {'parts': ['Hello world']}}
    assert parser._get_message_content(msg) == 'Hello world'

