
from django import forms

class ReportFilterForm(forms.Form):
    start_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type':'date'}))
    end_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type':'date'}))
    status = forms.ChoiceField(required=False, choices=[('', 'Any'), ('planning','Planning'), ('active','Active'), ('completed','Completed'), ('on-hold','On Hold')])
