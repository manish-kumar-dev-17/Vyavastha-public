from django import forms
from .models import IssueTicket, Building, CampusLocation, InfrastructureAsset


class IssueReportForm(forms.Form):
    title = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. Water leaking from ceiling in Lab 101, Broken bench'
        })
    )
    description = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Provide clear details: when did it start, exact physical spot, any safety concerns...'
        })
    )
    building = forms.ModelChoiceField(
        queryset=Building.objects.all(),
        empty_label="-- Select Campus Building / Block --",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_building'})
    )
    floor = forms.IntegerField(
        initial=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Floor (0 for Ground, 1, 2, etc.)'})
    )
    room_or_area = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Room number or specific area (e.g. AI Lab 101, East Restroom)'
        })
    )
    asset_id = forms.CharField(
        required=False,
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Asset ID if labeled on equipment (e.g. AST-ELEC-101)'
        })
    )
    category = forms.ChoiceField(
        choices=[('', '-- Let AI Classify Automatically (or Select Category) --')] + IssueTicket.CATEGORY_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    image = forms.ImageField(
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*',
            'id': 'issue_image_input'
        })
    )

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if not image:
            raise forms.ValidationError("Photographic evidence is required to report an issue.")
        from accounts.security import validate_uploaded_image_file
        try:
            validate_uploaded_image_file(image)
        except ValueError as e:
            raise forms.ValidationError(str(e))
        return image
