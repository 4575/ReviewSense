
from django import forms
from .models import Product, Review


class ProductForm(forms.ModelForm):

    class Meta:
        model = Product
        fields = ["name", "description"]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter product name"
            }),

            "description": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Describe your product",
                "rows": 4
            }),
        }

class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review
        fields = ["text", "rating", "review_date"]

        widgets = {
            "text": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Enter customer review...",
                "rows": 5
            }),

            "rating": forms.Select(
                choices=[
                    ("", "Select rating (optional)"),
                    (1, "1 Star"),
                    (2, "2 Stars"),
                    (3, "3 Stars"),
                    (4, "4 Stars"),
                    (5, "5 Stars"),
                ],
                attrs={"class": "form-select"}
            ),

            "review_date": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date"
            }),
        }
class CSVUploadForm(forms.Form):
    file = forms.FileField(
        widget=forms.FileInput(attrs={
            "class": "form-control",
            "accept": ".csv"
        })
    )

    def clean_file(self):
        uploaded_file = self.cleaned_data["file"]

        # Check file extension
        if not uploaded_file.name.lower().endswith(".csv"):
            raise forms.ValidationError(
                "Please upload a CSV file."
            )

        # Maximum file size: 5 MB
        max_size = 5 * 1024 * 1024

        if uploaded_file.size > max_size:
            raise forms.ValidationError(
                "File size cannot exceed 5 MB."
            )

        return uploaded_file