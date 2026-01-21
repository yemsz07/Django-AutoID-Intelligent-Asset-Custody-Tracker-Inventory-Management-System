from django.core.serializers import serialize
from django.views.generic import ListView, DeleteView
from .models import Product, Onloan
from .forms import OnloanForm, ProductForm, CnumForm, SnumForm
from django.core.paginator import Paginator
from django.contrib import messages
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from django.shortcuts import render, redirect, get_object_or_404
from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status
from .models import Product, Onloan
from .serializers import ProductSerializer, OnloanSerializer
from rest_framework.decorators import api_view
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import permission_classes
from drf_spectacular.utils import extend_schema
from django.urls import reverse_lazy
from drf_spectacular.utils import OpenApiParameter
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .forms import CnumForm, SnumForm
from .models import company_number, company_serial



#=========================================================
# DRF Views
#=========================================================


@extend_schema(
    request=ProductSerializer,
    responses={201: ProductSerializer},
    summary='Create a new product',
    description='Create a new product the system will generate a company_id and serial_number in categories table write 28 if Desktop 26 if Laptop and 29 Others',
    tags=['Products']
    )


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def drf_product_list(request):
    if request.method == 'GET':
        products = Product.objects.select_related('company_id', 'serial_number').order_by('-created_at')
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    request=ProductSerializer,
    responses={200: ProductSerializer, 404: None},
    summary='Get a product by ID',
    description='Get a product by ID',
    tags=['Products']
    )

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def drf_product_detail(request, pk):
    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = ProductSerializer(product)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = ProductSerializer(product, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    


#=========================================================
# Product Views Class
#=========================================================


class ProductListView(LoginRequiredMixin,ListView):
    model = Product
    template_name = 'Inventory/product_list.html'
    context_object_name = 'products'
    ordering = ['-created_at']
    paginate_by = 10

    def get_queryset(self):
        return Product.objects.select_related('company_id', 'serial_number', 'category').all()


class ProductDeleteView(LoginRequiredMixin,DeleteView):
    model = Product
    template_name = 'Inventory/product_confirm_delete.html'
    success_url = reverse_lazy('product_list')

@login_required
def loan_list(request):
    # Get the status filter from the request
    status_filter = request.GET.get('status')
    
    # Base queryset
    loans = Onloan.objects.all().order_by('-dated_borrowed')
    
    # Apply filters based on status
    if status_filter == 'returned':
        loans = loans.filter(is_returned=True)
    elif status_filter == 'on-loan':
        loans = loans.filter(is_returned=False)
    
    # Set up pagination
    paginator = Paginator(loans, 10)  # 10 items per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get counts for each status
    all_loans_count = Onloan.objects.count()
    on_loan_count = Onloan.objects.filter(is_returned=False).count()
    returned_count = Onloan.objects.filter(is_returned=True).count()
    
    context = {
        'page_obj': page_obj,
        'loans': page_obj.object_list,  # For backward compatibility
        'all_loans_count': all_loans_count,
        'on_loan_count': on_loan_count,
        'returned_count': returned_count,
        'current_status': status_filter if status_filter else 'all'
    }
    
    return render(request, 'Inventory/loan_list.html', context)
    

@login_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Updated successfully!")
            return redirect('product_list')
        else:
            # ITO ANG MAHALAGA: I-print sa terminal kung bakit MALI ang form
            print(form.errors) 
            messages.error(request, "May mali sa iyong entry. Pakicheck ang mga fields.")
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'Inventory/product_edit.html', {
        'form': form, 
        'product': product
    })

@login_required
def product_add(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        cnum_form = CnumForm(request.POST)
        snum_form = SnumForm(request.POST)
        
        if form.is_valid() and cnum_form.is_valid() and snum_form.is_valid():
            try:
                with transaction.atomic():
                    # 1. I-save muna ang related models
                    cnum = cnum_form.save() # Ito ang company_number object
                    snum = snum_form.save() # Ito ang company_serial object
                    
                    # 2. I-prepare ang product pero huwag munang i-save sa DB
                    product = form.save(commit=False)
                    
                    # 3. LINKING: Gamitin ang tamang field names mula sa models.py
                    # Sa models.py mo, 'company_id' ang tawag sa ForeignKey
                    product.company_id = cnum  
                    product.serial_number = snum
                    
                    # 4. Final Save
                    product.save()
                    
                    messages.success(request, "Product added successfully!")
                    return redirect('product_list')
            except Exception as e:
                # I-print sa terminal para makita mo kung anong error
                print(f"Error during save: {e}")
                messages.error(request, f"Database error: {e}")
    else:
        form = ProductForm()
        cnum_form = CnumForm()
        snum_form = SnumForm()
    
    return render(request, 'Inventory/product_add.html', {
        'form': form, 
        'cnum_form': cnum_form, 
        'snum_form': snum_form
    })


@login_required
def mark_returned(request, pk):
    loan = get_object_or_404(Onloan, pk=pk)
    if request.method == 'POST':
        loan.is_returned = True
        loan.dated_returned = timezone.now()
        loan.save()
        messages.success(request, f"Successfully marked {loan.product} as returned.")
        return redirect('loan_list')
    return redirect('loan_list')

@login_required
def borrow_product(request):
    if request.method == 'POST':
        form = OnloanForm(request.POST)
        if form.is_valid():
            # Create the loan record
            loan = form.save(commit=False)
            
            # Set the product's quantity
            product = loan.product
            if product.quantity >= loan.quantity:
                product.quantity -= loan.quantity
                product.save()
                
                # Save the loan with the current user
                loan.save()
                messages.success(request, 'Product borrowed successfully!')
                return redirect('loan_list')
            else:
                messages.error(request, 'Not enough quantity available!')
    else:
        form = OnloanForm()
    
    return render(request, 'Inventory/borrow_product.html', {'form': form})
