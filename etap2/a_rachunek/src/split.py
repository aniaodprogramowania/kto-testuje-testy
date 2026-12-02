def split_bill(total_cents, people):
    """Split a bill in cents among people (spec: README, stage 2A)."""
    share = total_cents // people
    return [share] * people
