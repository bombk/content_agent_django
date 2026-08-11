from django import forms


class RawInputForm(forms.Form):
    raw_input = forms.CharField(
        label="Raw text",
        widget=forms.Textarea(
            attrs={
                "rows": 8,
                "placeholder": "Paste your rough notes / draft text here…",
                "class": "raw-input",
            }
        ),
        min_length=5,
    )
