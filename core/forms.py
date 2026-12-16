from django import forms
from .models import Room

class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ["room_number", "number_of_beds", "occupied_beds", "status"]
        widgets = {
            "room_number": forms.TextInput(attrs={"class": "form-control"}),
            "number_of_beds": forms.NumberInput(attrs={"class": "form-control"}),
            "occupied_beds": forms.NumberInput(attrs={"class": "form-control"}),
            "status": forms.Select(attrs={"class": "form-control"}),
        }
