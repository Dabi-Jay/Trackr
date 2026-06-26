from django import forms
from .models import Expense

class LiabilityForm(forms.ModelForm):
    long_term = forms.BooleanField(required=False)

    class Meta:
        model = Expense
        fields = ['name', 'amount', 'interest_rate', 'date', 'end_date', 'long_term']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'interest_rate': forms.NumberInput(attrs={'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'long_term': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        long_term = cleaned_data.get('long_term')
        start_date = cleaned_data.get('date')
        end_date = cleaned_data.get('end_date')

        if long_term:
            # Field validations for long-term options
            if not end_date:
                self.add_error('end_date', 'An end date is required for long term liabilities.')
            elif start_date and end_date <= start_date:
                self.add_error('end_date', 'The end date must be after the start date.')
            
            if cleaned_data.get('interest_rate') is None:
                cleaned_data['interest_rate'] = 0.0
        else:
            # Clean up fields if it's just a regular one-time expense
            cleaned_data['end_date'] = None
            cleaned_data['interest_rate'] = 0.0

        return cleaned_data