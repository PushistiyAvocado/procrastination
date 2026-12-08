from django import forms

from .models import SiteRequest


class SiteRequestForm(forms.ModelForm):
    privacy_consent = forms.BooleanField(
        required=True,
        label='Согласен(на) на обработку данных, указанных в этой форме.',
    )

    class Meta:
        model = SiteRequest
        fields = ('full_name', 'email', 'service', 'message', 'privacy_consent')
        widgets = {
            'full_name': forms.TextInput(attrs={'autocomplete': 'name'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email'}),
            'message': forms.Textarea(attrs={'rows': 4}),
        }
