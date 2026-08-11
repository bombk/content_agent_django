from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from pipeline_app.models import PipelineRun
from pipeline_app.pipeline import run_pipeline


class Command(BaseCommand):
    help = "Run the editor -> scriptwriter -> translator pipeline from the command line."

    def add_arguments(self, parser):
        parser.add_argument(
            "text",
            nargs="?",
            help="Raw input text. If omitted, you'll be prompted interactively.",
        )
        parser.add_argument(
            "--no-save",
            action="store_true",
            help="Don't persist this run to the database.",
        )

    def handle(self, *args, **options):
        raw_input = options.get("text") or input("Raw text: ")

        if not settings.GROQ_API_KEY:
            raise CommandError("GROQ_API_KEY is not set. Add it to your .env file.")

        run = None
        if not options["no_save"]:
            run = PipelineRun.objects.create(raw_input=raw_input, status="pending")

        try:
            result = run_pipeline(
                raw_input=raw_input,
                api_key=settings.GROQ_API_KEY,
                model=settings.GROQ_MODEL,
            )
        except Exception as exc:  # noqa: BLE001
            if run:
                run.status = "failed"
                run.error_message = str(exc)
                run.save()
            raise CommandError(f"Pipeline failed: {exc}") from exc

        if run:
            run.edited_text = result.get("edited_text", "")
            run.script_text = result.get("script_text", "")
            run.final_output = result.get("final_output", "")
            run.status = "success"
            run.save()

        self.stdout.write(self.style.SUCCESS("\n=== Final Nepali Output ===\n"))
        self.stdout.write(result.get("final_output", ""))
