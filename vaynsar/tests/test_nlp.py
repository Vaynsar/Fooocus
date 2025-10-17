from backend.core.nlp_engine import NLPEngine


def test_intent_classification():
    nlp = NLPEngine()
    assert nlp.classify_intent("Turn on the lights") == "command"
    assert nlp.classify_intent("How are you?") == "question"
    assert nlp.classify_intent("Hello there") == "chat"


def test_conversation_memory():
    nlp = NLPEngine()
    nlp.process_input("Hello")
    nlp.process_input("Set a timer")
    assert len(nlp.conversation_history) == 2
