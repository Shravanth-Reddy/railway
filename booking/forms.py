from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone = forms.CharField(required=False)


class Meta:
    model = User
    fields = ('username', 'email', 'phone', 'password1', 'password2')


class PassengerForm(forms.Form):
    passenger_name = forms.CharField(max_length=200)
    passenger_age = forms.IntegerField()
    passenger_gender = forms.ChoiceField(choices=[('M','Male'),('F','Female'),('O','Other')])
    quota = forms.ChoiceField(choices=[('NORMAL','Normal'),('STUDENT','Student'),('SENIOR','Senior')])
    student_email = forms.EmailField(required=False)
    aadhaar_last4 = forms.CharField(max_length=4, required=False)