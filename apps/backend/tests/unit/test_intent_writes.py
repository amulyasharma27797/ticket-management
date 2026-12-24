from app.ai.agent.intent import detect_write_kind


def test_mistake_with_ticket_ref_prefers_description_update() -> None:
    message = (
        "I created a ticket by mistake. Please add this description to TCK-1002 instead: "
        "VPN drops overnight for the Dublin sales team after the firmware push."
    )
    assert detect_write_kind(message) == "update_description"


def test_plain_create_still_works() -> None:
    assert detect_write_kind("Please create a ticket about VPN issues") == "create_ticket"


def test_follow_up_with_context_falls_back_to_update_description() -> None:
    assert (
        detect_write_kind(
            "you can update the ticket, right?",
            context_ticket_ref="TCK-1002",
        )
        == "update_description"
    )
