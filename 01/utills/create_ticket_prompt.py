def create_ticket_prompt(ticket: str) -> str:
    return f"""
Analyze the following IT support ticket.

<TICKET>
{ticket}
</TICKET>
"""