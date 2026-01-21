from django.db import models, transaction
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

    TYPE_CHOICES = [
        ('L', 'Laptop'),
        ('D', 'Desktop'),
    ]

    device_type = models.CharField(
        max_length=1,
        choices=TYPE_CHOICES
    )

    company_id = models.CharField(
        max_length=50,
        unique=True,
        validators=[validate_company_id_format],
        editable=False,   # 🔒 hindi na pwedeng i-edit kahit saan
        help_text="Auto-generated. Format: 192-168-L0001"
    )

    def save(self, *args, **kwargs):
        """
        Auto-generate company_id ONLY on creation.
        Hindi na-o-overwrite sa edit.
        Safe sa sabay-sabay na create.
        """

        # 🔑 CREATE lang (hindi UPDATE)
        if self._state.adding:

            if not self.device_type:
                raise ValidationError(
                    "device_type is required to generate company_id"
                )

            prefix = "192-168"

            # 🔒 Transaction-safe
            with transaction.atomic():
                last_entry = (
                    company_number.objects
                    .select_for_update()
                    .filter(device_type=self.device_type)
                    .order_by('-id')
                    .first()
                )

                if last_entry and last_entry.company_id:
                    # Example: 192-168-L0012 -> 12
                    match = re.search(
                        rf"{self.device_type}(\d+)$",
                        last_entry.company_id
                    )
                    last_number = int(match.group(1)) if match else 0
                else:
                    last_number = 0

                new_number = last_number + 1

                self.company_id = (
                    f"{prefix}-{self.device_type}{new_number:04d}"
                )

        super().save(*args, **kwargs)

    def __str__(self):
        return self.company_id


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
    
    def save(self, *args, **kwargs):
        # PROTECT FOREIGN KEYS ON UPDATE
        if self.pk:
            original = Product.objects.get(pk=self.pk)
            if self.company_id is None:
                self.company_id = original.company_id
            if self.serial_number is None:
                self.serial_number = original.serial_number
            if self.category is None:
                self.category = original.category

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.company_id} - {self.serial_number} - {self.product_name}"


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