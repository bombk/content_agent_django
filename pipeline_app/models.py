from django.db import models


class PipelineRun(models.Model):
    """A single execution of the editor -> scriptwriter -> translator pipeline."""

    raw_input = models.TextField()
    edited_text = models.TextField(blank=True)
    script_text = models.TextField(blank=True)
    final_output = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("success", "Success"),
            ("failed", "Failed"),
        ],
        default="pending",
    )
    error_message = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        preview = (self.raw_input[:50] + "…") if len(self.raw_input) > 50 else self.raw_input
        return f"Run #{self.pk} ({self.status}): {preview}"
