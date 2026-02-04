from django.contrib import admin
from .models import Freshshop, Order

@admin.register(Freshshop)
class FreshshopAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'stock', 'is_available', 'created_at')
    list_editable = ('price', 'stock', 'is_available')
    search_fields = ('name',)
    list_filter = ('is_available', 'created_at')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'quantity', 'status', 'created_at')
    list_editable = ('status',)
    list_filter = ('status',)
