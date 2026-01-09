from django import forms
from .models import Employee


class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = [
            'employee_id',
            'phone',
            'department',
            'designation',
            'salary',
            'date_of_joining',
        ]
        widgets = {
            'date_of_joining': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Apply Bootstrap class to all fields
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'form-control'
            })
