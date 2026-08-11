from django.contrib import admin

from .models import PipelineRun


@admin.register(PipelineRun)
class PipelineRunAdmin(admin.ModelAdmin):
    list_display = ("id", "status", "created_at", "short_input")
    list_filter = ("status", "created_at")
    readonly_fields = (
        "raw_input",
        "edited_text",
        "script_text",
        "final_output",
        "status",
        "error_message",
        "created_at",
    )

    def short_input(self, obj: PipelineRun) -> str:
        return (obj.raw_input[:75] + "…") if len(obj.raw_input) > 75 else obj.raw_input

    short_input.short_description = "Raw input"
