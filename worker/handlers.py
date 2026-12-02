import time

from core.jobs import Handler, JobContext


def sample(context: JobContext) -> None:
    """Demonstration job: `items` steps of `seconds` each, with progress, log and cancellation between items."""
    items = int(context.params.get("items", 5))
    seconds = float(context.params.get("seconds", 0.2))
    for item in range(1, items + 1):
        context.check_cancel()
        time.sleep(seconds)
        context.progress(item / items)
        context.log("sample.item", item=item, of=items)
    context.metric["items"] = items


HANDLERS: dict[str, Handler] = {"sample": sample}
