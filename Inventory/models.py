from django.db import models
from django.core.exceptions import ValidationError
import re
import random
import string




def validate_company_id_format(value):
    pattern = r'^\d{3}-\d{3}-[A-Z]\d{4}$'
    if not re.match(pattern, value):
        raise ValidationError(
            'Company ID must be in the format XXX-XXX-XXXX (e.g., 192-168-0001)'
        )

def validate_serial_number_format(value):
    pattern = r'^[A-Z]{3}-\d{3}-[A-Z\d]{4}$'
    if not re.match(pattern, value):
        raise ValidationError(
            'Serial number must be in the format XXX-XXX-XXXX (e.g., ABC-123-4D56)'
        )

class company_number(models.Model):
    # Dagdagan natin ng 'type' field para malaman kung L o D
    TYPE_CHOICES = [
        ('L', 'Laptop'),
        ('D', 'Desktop'),
    ]
    device_type = models.CharField(max_length=1, choices=TYPE_CHOICES, null=True)
    
    company_id = models.CharField(
        max_length=50,
        unique=True,
        validators=[validate_company_id_format],
        help_text="Format: 192-168-X000 (e.g., 192-168-L0001)",
        null=True,
        blank=True
    )

    def save(self, *args, **kwargs):
        if not self.company_id and self.device_type:
            prefix = "192-168"
            # Find the last entry with the same device type
            last_entry = company_number.objects.filter(
                device_type=self.device_type,
                company_id__isnull=False
            ).order_by('id').last()

            if last_entry and last_entry.company_id:
                try:
                    # Extract the number after the device type
                    # Example: "192-168-L0012" -> "0012" -> 12
                    last_num_str = last_entry.company_id.split(self.device_type)[-1]
                    new_number = int(last_num_str) + 1
                except (ValueError, IndexError):
                    new_number = 1
            else:
                new_number = 1

        # Format: 192-168- + L/D + 0001
        self.company_id = f"{prefix}-{self.device_type}{new_number:04d}"
    
        super().save(*args, **kwargs)

    def __str__(self):
        return self.company_id if self.company_id else f"New {self.get_device_type_display()}"
    

class company_serial(models.Model):
    serial_number = models.CharField(
        max_length=15,
        unique=True,
        validators=[validate_serial_number_format],
        help_text="Format: XXX-XXX-XXXX"
    )

    def __str__(self):
        return self.serial_number

    @classmethod
    def generate_serial(cls):
        while True:
            part1 = ''.join(random.choices(string.ascii_uppercase, k=3))
            part2 = ''.join(random.choices(string.digits, k=3))
            part3 = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
            serial = f"{part1}-{part2}-{part3}"
            if not cls.objects.filter(serial_number=serial).exists():
                return serial       

    def save(self, *args, **kwargs):
        if not self.serial_number:
            self.serial_number = self.generate_serial()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.serial_number

class Categories(models.Model):
    category_name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.category_name     

class Product(models.Model):
    company_id = models.ForeignKey('company_number', on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    serial_number = models.ForeignKey('company_serial', on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    category = models.ForeignKey('Categories', on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    product_name = models.CharField(max_length=100)
    description = models.TextField()
    quantity = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.company_id} - {self.serial_number} - {self.product_name} - {self.quantity} - {self.category} - {self.created_at}"


class Onloan(models.Model):
    cnumber = models.ForeignKey(company_number, on_delete=models.SET_NULL, null=True, blank=True, related_name='onloans')
    snumber = models.ForeignKey(company_serial, on_delete=models.SET_NULL, null=True, blank=True, related_name='onloans')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='borrowers')
    name = models.CharField(max_length=100)
    contact = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    dated_borrowed = models.DateTimeField(auto_now_add=True)
    dated_returned = models.DateTimeField(null=True, blank=True)
    is_returned = models.BooleanField(default=False)
    quantity = models.PositiveIntegerField(default=1)
    
    def __str__(self):
        return f"{self.product.product_name} - {self.name} - {self.is_returned}" + {self.dated_borrowed} + {self.dated_returned}