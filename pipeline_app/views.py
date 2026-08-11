import logging

from django.conf import settings
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import RawInputForm
from .models import PipelineRun
from .pipeline import run_pipeline

logger = logging.getLogger(__name__)


def index(request):
    """Show the submission form plus a list of recent runs."""
    if request.method == "POST":
        form = RawInputForm(request.POST)
        if form.is_valid():
            return _execute_and_redirect(request, form.cleaned_data["raw_input"])
    else:
        form = RawInputForm()

    recent_runs = PipelineRun.objects.all()[:10]
    return render(
        request,
        "pipeline_app/index.html",
        {"form": form, "recent_runs": recent_runs},
    )


def _execute_and_redirect(request, raw_input: str):
    run = PipelineRun.objects.create(raw_input=raw_input, status="pending")

    if not settings.GROQ_API_KEY:
        run.status = "failed"
        run.error_message = "GROQ_API_KEY is not set. Add it to your .env file."
        run.save()
        messages.error(request, run.error_message)
        return redirect("pipeline_app:detail", pk=run.pk)

    try:
        result = run_pipeline(
            raw_input=raw_input,
            api_key=settings.GROQ_API_KEY,
            model=settings.GROQ_MODEL,
        )
        run.edited_text = result.get("edited_text", "")
        run.script_text = result.get("script_text", "")
        run.final_output = result.get("final_output", "")
        run.status = "success"
        run.save()
    except Exception as exc:  # noqa: BLE001 — surface any pipeline error to the user
        logger.exception("Pipeline run failed")
        run.status = "failed"
        run.error_message = str(exc)
        run.save()
        messages.error(request, f"Pipeline failed: {exc}")

    return redirect("pipeline_app:detail", pk=run.pk)


def detail(request, pk: int):
    run = get_object_or_404(PipelineRun, pk=pk)
    return render(request, "pipeline_app/detail.html", {"run": run})


def history(request):
    runs = PipelineRun.objects.all()
    return render(request, "pipeline_app/history.html", {"runs": runs})
