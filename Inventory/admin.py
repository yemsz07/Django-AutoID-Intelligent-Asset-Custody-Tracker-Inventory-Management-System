from django.contrib import admin
from .models import Product, Onloan, company_number, company_serial, Categories

admin.site.register(Product)
admin.site.register(Onloan)
admin.site.register(company_number)
admin.site.register(company_serial)
admin.site.register(Categories)