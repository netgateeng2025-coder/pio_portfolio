# projects/forms.py
from django import forms
from .models import Rating, Comment


class RatingForm(forms.ModelForm):
    class Meta:
        model = Rating
        fields = ['stars']
        widgets = {
            'stars': forms.HiddenInput(),  # we'll use JS stars widget or radio
        }

    def clean_stars(self):
        stars = self.cleaned_data['stars']
        if not (1 <= stars <= 5):
            raise forms.ValidationError("Rating must be between 1 and 5 stars.")
        return stars


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['name', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Your comment...'}),
        }


from .models import ProjectUpdate, StageImage

class ProjectUpdateForm(forms.ModelForm):
    class Meta:
        model = ProjectUpdate
        fields = ['stage', 'description']
        widgets = {
            'stage': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class StageImageForm(forms.ModelForm):
    # Field to handle multiple file uploads
    images = forms.FileField(widget=MultipleFileInput(attrs={'multiple': True, 'class': 'form-control'}), required=False)

    class Meta:
        model = StageImage
        fields = []  # We don't include 'image' here because we handle it manually in the view
