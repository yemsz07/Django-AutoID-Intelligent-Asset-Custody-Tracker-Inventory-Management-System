
from rest_framework import serializers
from django.db import transaction
from .models import Product, Onloan, company_number, company_serial, Categories

class CnumSerializer(serializers.ModelSerializer):
    class Meta:
        model = company_number
        fields = ['company_id']

class SnumSerializer(serializers.ModelSerializer):
    class Meta:
        model = company_serial
        fields = ['serial_number']

class CategoriesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categories
        # Base sa model mo, 'category_name' ang field, hindi 'category_type'
        fields = ['id', 'category_name']

class ProductSerializer(serializers.ModelSerializer):
    device_type = serializers.ChoiceField(choices=['L', 'D'], write_only=True)
    device_type_display = serializers.CharField(source='company_id.get_device_type_display', read_only=True)
    company_id_str = serializers.CharField(source='company_id.company_id', read_only=True)
    serial_number_str = serializers.CharField(source='serial_number.serial_number', read_only=True)
    
    # Gagamit tayo ng 'category' dahil ito ang eksaktong pangalan sa Product model mo
    category = serializers.PrimaryKeyRelatedField(queryset=Categories.objects.all())
    # Para makita mo rin ang pangalan ng category sa response
    category_name = serializers.CharField(source='category.category_name', read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'product_name', 'description', 'quantity', 
            'category', 'category_name',
            'device_type', 'device_type_display', 
            'company_id_str', 'serial_number_str', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def create(self, validated_data):
        device_type = validated_data.pop('device_type', None)

        with transaction.atomic():
            new_cnum = company_number.objects.create(device_type=device_type)
            new_snum = company_serial.objects.create()

            product = Product.objects.create(
                company_id=new_cnum,
                serial_number=new_snum,
                **validated_data # Dito papasok ang 'category' object
            )
            return product


class OnloanSerializer(serializers.ModelSerializer):

    class Meta:
        model = Onloan
        fields = [
        'id',
        'product', 
        'name', 
        'contact', 
        'email', 
        'address', 
        'dated_borrowed', 
        'dated_returned', 
        'is_returned', 
        'quantity'
        ]

        read_only_fields = ['id', 'dated_borrowed','dated_returned','is_returned']

    