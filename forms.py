from django import forms
from .models import Album, Photo
from django.contrib.auth.models import User


class AlbumForm(forms.ModelForm):
    """Form for creating and editing albums."""
    collaborators = forms.ModelMultipleChoiceField(
        queryset=User.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        help_text="Select users to collaborate on this album"
    )

    class Meta:
        model = Album
        fields = ['title', 'description', 'privacy', 'collaborators']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Album Title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Album description'
            }),
            'privacy': forms.Select(attrs={
                'class': 'form-control'
            }),
        }


class PhotoForm(forms.ModelForm):
    """Form for uploading and editing photos."""
    class Meta:
        model = Photo
        fields = ['title', 'description', 'image']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Photo Title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Photo description'
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
        }


# Keep legacy form for backward compatibility
class RecipePhotoForm(forms.ModelForm):
    class Meta:
        model = Photo
        fields = ['title', 'description', 'image']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'E.g., Spicy Tacos'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }