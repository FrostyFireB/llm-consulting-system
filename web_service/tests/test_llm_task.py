from app.tasks.llm_tasks import llm_request


def test_llm_task_calls_openrouter_client(monkeypatch):
    def fake_ask_openrouter(messages, temperature):
        assert messages == [
            {
                "role": "user",
                "content": "Test prompt",
            }
        ]
        assert temperature == 0.7
        return "Task result"

    monkeypatch.setattr(
        "app.tasks.llm_tasks.ask_openrouter",
        fake_ask_openrouter,
    )

    result = llm_request.run("Test prompt")

    assert result == "Task result"