from django import forms
from .models import Product, Onloan, company_number, company_serial, Categories


class CnumForm(forms.ModelForm):
    class Meta:
        model = company_number
        fields = ['device_type']  # Changed from 'product_code' to 'company_id'
        widgets = {
            'device_type': forms.Select(attrs={
                'class': 'form-control',
            })
        }
        labels = {
            'device_type': 'Device Classification',
        }
        help_texts = {
            'device_type': 'Select if the unit is a Laptop or Desktop to generate the ID.'
        }

class SnumForm(forms.ModelForm):
    class Meta:
        model = company_serial
        fields = []
        widgets = {
            'serial_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter serial number (e.g., ABC-123-4D56)'
            })
        }
        help_texts = {
            'serial_number': 'Format: XXX-XXX-XXXX (e.g., ABC-123-4D56)'
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        # Siguraduhin na 'company_id' ay kasama dito
        fields = ['company_id', 'product_name', 'category', 'description', 'quantity'] 

        widgets = {
            # Gamitin ang Select widget para sa ForeignKey dropdown
            'company_id': forms.Select(attrs={'class': 'form-control'}),
            'product_name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
        }
        
    def __init__(self, *args, **kwargs):
        super(ProductForm, self).__init__(*args, **kwargs)
        # Optional: Dito mo lagyan ng label kung gusto mong baguhin ang text
        self.fields['company_id'].label = "Company ID"
        # Para masiguradong ang display sa dropdown ay yung ID string
        self.fields['company_id'].queryset = company_number.objects.all()

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Categories
        fields = ['category_name']

        widgets = {
            'category_name': forms.TextInput(attrs={'class': 'form-control'}),
        }


class OnloanForm(forms.ModelForm):
    class Meta:
        model = Onloan
        fields = ['cnumber', 'snumber', 'product', 'name', 'contact', 'email', 'address', 'quantity']

        widgets = {
            'cnumber': forms.Select(attrs={'class': 'form-control'}),
            'snumber': forms.Select(attrs={'class': 'form-control'}),
            'product': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'contact': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['product'].queryset = Product.objects.filter(quantity__gt=0)
        self.fields['cnumber'].queryset = company_number.objects.all()
        self.fields['snumber'].queryset = company_serial.objects.all()
