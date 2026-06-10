# Maple Carpet Voice Agent

AI-powered outbound calling agent for a carpet store's weekend sale.

## Features

- **40% off weekend sale pitch** - Stays on facts, never invents pricing
- **Books appointments** - Free in-home measure scheduling
- **Handles objections** - "How much?", "When?", "Not interested"
- **Do-not-call detection** - Detects frustrated, hostile, or explicit removal requests
- **Outcome logging** - Tracks booked / interested / callback / DNC

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env

# Run the server
python main.py
```

Open http://localhost:8000/simulate

## Demo Walkthrough

### Happy Path
```
Agent: Hi, is this Sarah? This is calling from Maple Carpet and Flooring —
       just reaching out with some quick good news. Do you have 30 seconds?

Customer: sure

Agent: We're running 40% off all carpet and flooring this weekend only.
       Since you've shopped with us before, wanted to make sure you knew.
       We're also doing free in-home measures. Would you like me to book one?

Customer: how much would it cost?

Agent: It depends on room size and material — that's why the free measure
       is great. They'll give you an exact quote on the spot, no pressure.

Customer: ok saturday morning

Agent: Perfect! I've got you down for Saturday morning. Thanks Sarah!

→ OUTCOME: BOOKED
```

### Do-Not-Call Detection
```
Customer: Look, I'm really not interested

Agent: I completely understand — sorry to have interrupted.
       Taking you off the list. Take care.

→ OUTCOME: DO_NOT_CALL
```

## Endpoints

| Endpoint | Description |
|----------|-------------|
| `/simulate` | Interactive call simulator |
| `/outcomes` | View call results summary |

## Stack

- **FastAPI** - Web server
- **Claude 3.5 Sonnet** - Conversation AI
- **Twilio** - Phone calls (optional)

## Architecture

```
Customer List → Twilio (calls) → Claude (conversation) → Outcomes (logged)
```

## Guardrails

- Never invents pricing, financing, or timelines
- Honors "remove me" immediately
- Discloses AI status when asked
- Exits gracefully after 2 rejections
- Detects frustrated tone and backs off

## What's Next

- [ ] Batch calling (auto-dial customer list)
- [ ] SMS confirmations after booking
- [ ] ElevenLabs voice (more natural)
- [ ] Sentiment scoring dashboard
